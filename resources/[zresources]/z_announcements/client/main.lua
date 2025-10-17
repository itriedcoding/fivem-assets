local RES = 'z_announcements'
local key = ('z:%s:active'):format(RES)

local function notify(msg)
    if zCore and zCore.notify then
        zCore.notify('[' .. RES .. '] ' .. msg)
    else
        BeginTextCommandThefeedPost('STRING')
        AddTextComponentSubstringPlayerName('[' .. RES .. '] ' .. msg)
        EndTextCommandThefeedPostTicker(false, false)
    end
end

local cmd = ('z_%s_toggle'):format(RES)
RegisterCommand(cmd, function()
    local newState = not (LocalPlayer.state[key] == true)
    TriggerServerEvent(('z_%s:server:action'):format(RES), { state = newState })
end, false)
RegisterKeyMapping(cmd, ('Toggle ' .. RES), 'keyboard', 'F6')

local playerBag = ('player:%s'):format(GetPlayerServerId(PlayerId()))
AddStateBagChangeHandler(key, playerBag, function(_, _k, value)
    notify(value and 'Enabled' or 'Disabled')
end)

exports(('client_%s_isActive'):format(RES), function()
    return LocalPlayer.state[key] == true
end)
