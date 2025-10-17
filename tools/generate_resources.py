#!/usr/bin/env python3
import os
from pathlib import Path

BASE = Path('/workspace/resources/[zresources]')

RES_JS = [
  'z_ui','z_notifications','z_dispatch','z_radio','z_progress','z_voices','z_map','z_interactions','z_adminpanel','z_announcements'
]

RES_LUA = [
  'z_admin','z_anticheat','z_banking','z_billing','z_blackmarket','z_boats','z_cameras','z_carry','z_cctv','z_crafting',
  'z_duty','z_drugs','z_emotes','z_ems','z_farming','z_fishing','z_fuel','z_garage','z_gangs','z_housing',
  'z_hunting','z_inventory','z_jobs','z_jewelry','z_license','z_lumberjack','z_mechanic','z_mining','z_npc','z_parking',
  'z_pets','z_police','z_realestate','z_robbery','z_safezones','z_security','z_shops','z_stash','z_status','z_taxi',
  'z_tow','z_trains','z_trucking','z_tuner','z_vehicles','z_weather','z_time','z_traffic','z_ai','z_clothing',
  'z_barbershop','z_boosting'
]

ALL = RES_LUA + RES_JS

FX_HEADER_LUA = """fx_version 'cerulean'
game 'gta5'

lua54 'yes'

name '{RES}'
author 'zsuite'
description 'Advanced {RES} system'
version '1.0.0'

dependencies {{ 'z_core' }}

shared_scripts {{
  '@z_core/shared/import.lua',
  'shared/config.lua'
}}

client_scripts {{
  'client/main.lua'
}}

server_scripts {{
  'server/main.lua'
}}
"""

FX_HEADER_JS = """fx_version 'cerulean'
game 'gta5'

lua54 'yes'

name '{RES}'
author 'zsuite'
description 'Advanced {RES} system'
version '1.0.0'

dependencies {{ 'z_core' }}

shared_scripts {{
  '@z_core/shared/import.lua',
  'shared/config.lua'
}}

client_scripts {{
  'client/main.lua'
}}

server_scripts {{
  'server/server.js'
}}
"""

SERVER_LUA_COMMON = """
local RES = '{RES}'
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
"""

CLIENT_LUA_COMMON = """
local RES = '{RES}'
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
    TriggerServerEvent(('z_%s:server:action'):format(RES), {{ state = newState }})
end, false)
RegisterKeyMapping(cmd, ('Toggle ' .. RES), 'keyboard', 'F6')

local playerBag = ('player:%s'):format(GetPlayerServerId(PlayerId()))
AddStateBagChangeHandler(key, playerBag, function(_, _k, value)
    notify(value and 'Enabled' or 'Disabled')
end)

exports(('client_%s_isActive'):format(RES), function()
    return LocalPlayer.state[key] == true
end)
"""

SERVER_JS_COMMON = """
const RES = '{RES}';
const key = `z:${RES}:active`;
const rateLimits = new Map();

function throttle(src, k, limit, windowMs) {{
  const now = GetGameTimer();
  if (!rateLimits.has(src)) rateLimits.set(src, new Map());
  const bucket = rateLimits.get(src);
  const rec = bucket.get(k) || {{ count: 0, windowStart: now }};
  if (now - rec.windowStart > windowMs) {{
    rec.count = 0;
    rec.windowStart = now;
  }}
  rec.count += 1;
  bucket.set(k, rec);
  return rec.count <= limit;
}}

onNet(`z_${RES}:server:action`, (payload) => {{
  const src = global.source;
  if (!throttle(src, 'action', 5, 10000)) {{
    DropPlayer(String(src), 'Rate limit exceeded.');
    return;
  }}
  const p = Player(Number(src));
  if (!p) return;
  const newState = payload && payload.state === true;
  p.state.set(key, newState, true);
  emitNet(`z_${RES}:client:sync`, src, newState);
}});

exports(`server_${RES}_isActive`, (playerId) => {{
  const p = Player(Number(playerId));
  if (!p) return false;
  return p.state && p.state[key] === true;
}});
"""

SHARED_CONFIG = """
Config = {}
Config.Enabled = true
"""

ADVANCED_EXTRAS = {
  'z_banking': {
    'server': """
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
"""
  },
  'z_police': {
    'server': """
RegisterNetEvent('z_police:server:cuff', function(target)
    local src = source
    if not zCore or not zCore.hasAce or not zCore.hasAce(src, 'z.police') then return end
    TriggerClientEvent('z_police:client:cuff', target, true)
end)
"""
  },
  'z_inventory': {
    'server': """
local inventories = {}
exports('addItem', function(playerId, item, count)
    local inv = inventories[playerId] or {}
    inv[item] = (inv[item] or 0) + (count or 1)
    inventories[playerId] = inv
    return true
end)
exports('getInventory', function(playerId)
    return inventories[playerId] or {}
end)
"""
  },
  'z_crafting': {
    'server': """
local recipes = { ['wood']=2, ['metal']=1 }
exports('canCraftBasicTool', function(playerId)
    local inv = exports['z_inventory']:getInventory(playerId)
    return (inv['wood'] or 0) >= 2 and (inv['metal'] or 0) >= 1
end)
"""
  },
  'z_shops': {
    'server': """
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
"""
  }
}

def write_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content.lstrip('\n'))


def make_lua_resource(res: str):
    base = BASE / res
    write_file(base / 'fxmanifest.lua', FX_HEADER_LUA.format(RES=res))
    write_file(base / 'shared' / 'config.lua', SHARED_CONFIG)
    server_code = SERVER_LUA_COMMON.format(RES=res)
    extra = ADVANCED_EXTRAS.get(res, {}).get('server') if isinstance(ADVANCED_EXTRAS.get(res), dict) else None
    if extra:
        server_code = server_code + "\n" + extra
    write_file(base / 'server' / 'main.lua', server_code)
    write_file(base / 'client' / 'main.lua', CLIENT_LUA_COMMON.format(RES=res))


def make_js_resource(res: str):
    base = BASE / res
    write_file(base / 'fxmanifest.lua', FX_HEADER_JS.format(RES=res))
    # Server implemented in JS
    write_file(base / 'server' / 'server.js', SERVER_JS_COMMON.format(RES=res))
    # Client implemented in Lua
    write_file(base / 'shared' / 'config.lua', SHARED_CONFIG)
    write_file(base / 'client' / 'main.lua', CLIENT_LUA_COMMON.format(RES=res))


def main():
    # Create all resources
    for r in RES_LUA:
        make_lua_resource(r)
    for r in RES_JS:
        make_js_resource(r)

    # Write server.cfg
    cfg_lines = [
        '# FiveM server configuration (generated)',
        'set onesync on',
        'sv_enforceGameBuild 2699',
        'ensure z_core',
    ]
    for r in RES_LUA:
        cfg_lines.append(f'ensure {r}')
    for r in RES_JS:
        cfg_lines.append(f'ensure {r}')
    server_cfg = Path('/workspace/server.cfg')
    write_file(server_cfg, "\n".join(cfg_lines) + "\n")

    print(f'Generated {len(ALL)+1} resources (including z_core).')

if __name__ == '__main__':
    main()
