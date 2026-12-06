/* Modelo de progressão independente de motor. Funciona no navegador e em Node. */
function iniciar(metas) {
  if (!Array.isArray(metas) || metas.length === 0 || metas.some(m =>
    !m || typeof m.id !== "string" || !m.id.trim() || !Number.isInteger(m.quantidade) || m.quantidade < 1)) {
    throw new Error("Cada meta precisa de identificador e quantidade positiva.");
  }
  if (new Set(metas.map(m => m.id)).size !== metas.length) throw new Error("Metas duplicadas.");
  return { metas: metas.map(m => ({ ...m, atual: 0 })), eventos: new Set(), concluido: false };
}
function registrar(estado, metaId, eventoId) {
  if (!eventoId || estado.eventos.has(eventoId) || estado.concluido) return false;
  const meta = estado.metas.find(m => m.id === metaId);
  if (!meta || meta.atual >= meta.quantidade) return false;
  estado.eventos.add(eventoId);
  meta.atual += 1;
  estado.concluido = estado.metas.every(m => m.atual === m.quantidade);
  return true;
}
if (typeof module !== "undefined") module.exports = { iniciar, registrar };
