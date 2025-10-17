local RES = 'z_police'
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


RegisterNetEvent('z_police:server:cuff', function(target)
    local src = source
    if not zCore or not zCore.hasAce or not zCore.hasAce(src, 'z.police') then return end
    TriggerClientEvent('z_police:client:cuff', target, true)
end)
