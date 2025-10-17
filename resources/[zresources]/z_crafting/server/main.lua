local RES = 'z_crafting'
local key = ('z:%s:active'):format(RES)

RegisterNetEvent(('z_%s:server:action'):format(RES), function(payload)
    local src = source
    if zCore and zCore.throttle and not zCore.throttle(src, 'action', 5, 10000) then
        DropPlayer(src, 'Rate limit exceeded.')
        return
    end
    local p = Player(src)
    if not p then return end
    local newState = payload and payload.state == true
    p.state:set(key, newState, true)
    TriggerClientEvent(('z_%s:client:sync'):format(RES), src, newState)
end)

exports(('server_%s_isActive'):format(RES), function(playerId)
    local p = Player(playerId)
    if not p then return false end
    return p.state and p.state[key] == true
end)


local recipes = { ['wood']=2, ['metal']=1 }
exports('canCraftBasicTool', function(playerId)
    local inv = exports['z_inventory']:getInventory(playerId)
    return (inv['wood'] or 0) >= 2 and (inv['metal'] or 0) >= 1
end)
