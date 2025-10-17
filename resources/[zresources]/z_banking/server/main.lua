local RES = 'z_banking'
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


RegisterNetEvent('z_banking:server:transfer', function(targetId, amount)
    local src = source
    if type(amount) ~= 'number' or amount <= 0 then return end
    if not zCore or not zCore.throttle or not zCore.throttle(src, 'bank_xfer', 3, 10000) then return end
    local p = Player(src); local t = Player(targetId)
    if not p or not t then return end
    local from = p.state.bank or 0
    if from < amount then return end
    p.state:set('bank', from - amount, true)
    t.state:set('bank', (t.state.bank or 0) + amount, true)
    TriggerClientEvent('z_banking:client:notify', src, ('Sent $%s'):format(amount))
    TriggerClientEvent('z_banking:client:notify', targetId, ('Received $%s'):format(amount))
end)
