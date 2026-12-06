-- ModuleScript. Uma instância por rodada ou jogador no servidor.
local Objetivo = {}
function Objetivo.novo(alvo)
	assert(type(alvo) == "number" and alvo >= 1 and alvo % 1 == 0, "alvo inteiro positivo")
	local vistos = {}
	local atual = 0
	local rodada = {}
	function rodada.registrar(id)
		if type(id) ~= "string" or id == "" or vistos[id] or atual >= alvo then
			return false, atual, atual == alvo
		end
		vistos[id] = true
		atual += 1
		return true, atual, atual == alvo
	end
	function rodada.reiniciar()
		table.clear(vistos)
		atual = 0
	end
	return rodada
end
return Objetivo
