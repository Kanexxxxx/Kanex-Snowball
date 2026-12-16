---
name: pagamento-em-sandbox
description: Implementar e validar fluxos de pagamento, PIX, checkout e assinaturas estritamente em ambiente sandbox antes de qualquer ativação em produção.
---

# Pagamentos, PIX e assinaturas em modo Sandbox

## Quando usar
- Em qualquer e-commerce, sistema de agendamento com entrada PIX, SaaS ou bot de assinaturas (Asaas, Stripe, Mercado Pago, etc.).

## Guardrails arquiteturais obrigatórios
1. **Sandbox por padrão:** chaves e URLs base devem apontar exclusivamente para ambiente de homologação/sandbox até revisão explícita e autorização humana.
2. **Nenhuma chave no repositório:** credenciais ficam exclusivamente em variáveis de ambiente locais (`.env` listado no `.gitignore`) e nunca são impressas em logs ou enviadas a agentes de revisão.
3. **Bloqueio de cobrança real acidental:** adicione trava explícita no código impedindo cobrança real em ambiente local/dev sem flag e confirmação explícita do proprietário.
4. **Checklist de validação em sandbox:**
   - `/health` respondendo HTTP 200 sem chaves de produção.
   - Criação de cobrança/PIX teste, simulação de aprovação, simulação de recusa/expiração e simulação de webhook duplicado (idempotência).
   - Verificação de estorno/cancelamento e revogação de acesso quando o plano expira.

## Proibição
- Nunca executar cobrança real ou criar conta financeira/bancária em nome do usuário sem autorização expressa.

## Estados do pagamento (escreva antes do código)

| De | Para | Quem causa | Proibido |
|---|---|---|---|
| criado | aguardando | o sistema gera a cobrança | — |
| aguardando | pago | aviso (webhook) do meio de pagamento, conferido | marcar como pago pela tela do cliente |
| aguardando | expirado | prazo da cobrança venceu | cobrar de novo a mesma intenção sem nova cobrança |
| aguardando | cancelado | cliente ou loja desistem antes de pagar | — |
| pago | estornado | loja devolve, ou disputa perdida | estornar duas vezes |
| pago | entregue | loja confirma | entregar antes de pago, salvo regra escrita |

Toda passagem fora da tabela é recusada pelo código e registrada.

## Exemplo mínimo neutro (Python, só biblioteca padrão)

Serve para entender a forma; adapte ao meio de pagamento escolhido. Não é integração homologada.

```python
import hashlib, hmac, sqlite3, time

db = sqlite3.connect("loja.db", isolation_level=None)
db.executescript("""
CREATE TABLE IF NOT EXISTS pedido (id TEXT PRIMARY KEY, centavos INTEGER NOT NULL CHECK (centavos > 0),
  estado TEXT NOT NULL DEFAULT 'aguardando', expira_em INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS idempotencia (chave TEXT PRIMARY KEY, pedido_id TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS aviso_recebido (id_evento TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS auditoria (quando INTEGER, pedido_id TEXT, de TEXT, para TEXT, motivo TEXT);
""")
PERMITIDO = {("aguardando", "pago"), ("aguardando", "expirado"), ("aguardando", "cancelado"),
             ("pago", "estornado"), ("pago", "entregue")}

def criar_pedido(chave_idempotencia: str, pedido_id: str, centavos: int, prazo_s: int = 1800) -> str:
    """Botão apertado duas vezes devolve o mesmo pedido, mesmo depois de reiniciar o servidor."""
    db.execute("BEGIN IMMEDIATE")
    try:
        linha = db.execute("SELECT pedido_id FROM idempotencia WHERE chave=?", (chave_idempotencia,)).fetchone()
        if not linha:
            db.execute("INSERT INTO pedido (id, centavos, expira_em) VALUES (?,?,?)",
                       (pedido_id, centavos, int(time.time()) + prazo_s))
            db.execute("INSERT INTO idempotencia VALUES (?,?)", (chave_idempotencia, pedido_id))
        db.execute("COMMIT")
        return linha[0] if linha else pedido_id
    except Exception:
        db.execute("ROLLBACK")  # valor inválido (centavos <= 0) não deixa a transação presa
        raise

def mudar_estado(pedido_id: str, para: str, motivo: str) -> bool:
    db.execute("BEGIN IMMEDIATE")
    de = db.execute("SELECT estado FROM pedido WHERE id=?", (pedido_id,)).fetchone()
    if not de or (de[0], para) not in PERMITIDO:
        db.execute("ROLLBACK")
        return False
    db.execute("UPDATE pedido SET estado=? WHERE id=?", (para, pedido_id))
    db.execute("INSERT INTO auditoria VALUES (?,?,?,?,?)", (int(time.time()), pedido_id, de[0], para, motivo))
    db.execute("COMMIT")
    return True

def receber_aviso(corpo: bytes, assinatura: str, segredo: bytes, id_evento: str, pedido_id: str) -> int:
    """Aviso com assinatura errada: 401. Aviso repetido: 200 sem efeito. Pagamento depois do prazo: não vira pago."""
    esperado = hmac.new(segredo, corpo, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(esperado, assinatura):
        return 401
    try:
        db.execute("INSERT INTO aviso_recebido VALUES (?)", (id_evento,))
    except sqlite3.IntegrityError:
        return 200
    expira = db.execute("SELECT expira_em FROM pedido WHERE id=?", (pedido_id,)).fetchone()
    if expira and time.time() > expira[0]:
        mudar_estado(pedido_id, "expirado", "aviso chegou depois do prazo; estornar pelo painel do meio de pagamento")
        return 200
    mudar_estado(pedido_id, "pago", f"aviso {id_evento}")
    return 200
```

Testes que precisam existir: botão duas vezes (um pedido só), aviso repetido (pago uma vez), assinatura errada
(recusa), aviso depois do prazo (não vira pago), estorno duas vezes (segunda recusada), centavos zero (recusa).
A sequência completa de um sistema com dinheiro está em `docs/guias/sistema-com-dinheiro-e-dados.md`.

## Diferenças por modalidade (confira na documentação do meio escolhido)

| Modalidade | O que muda no desenho |
|---|---|
| Pix | cobrança com prazo; confirmação quase imediata pelo aviso; devolução por mecanismo próprio do Pix, não por chargeback |
| Cartão | pode ser recusado, parcelado e contestado pelo cliente semanas depois (chargeback); guarde prova de entrega |
| Boleto | confirmação leva dias úteis; o pedido fica aguardando por mais tempo; prazo de vencimento |
| Assinatura | renovação automática pode falhar; defina quantas tentativas e quando cortar o acesso |
| Divisão entre vendedores (marketplace) | só por parceiro autorizado com divisão de pagamento; veja `docs/guias/riscos-por-tipo-de-negocio.md` |

Esta skill não substitui a homologação do meio de pagamento nem a conferência com contador e advogado quando o
dinheiro é de terceiros.
