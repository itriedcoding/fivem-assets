local RES = 'z_shops'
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


RegisterNetEvent('z_shops:server:buy', function(item, price)
    local src = source
    if type(price) ~= 'number' or price <= 0 then return end
    local p = Player(src)
    if not p then return end
    local cash = p.state.cash or 0
    if cash < price then return end
    p.state:set('cash', cash - price, true)
    exports['z_inventory']:addItem(src, item, 1)
    TriggerClientEvent('z_shops:client:notify', src, ('Purchased %s for $%s'):format(item, price))
end)
