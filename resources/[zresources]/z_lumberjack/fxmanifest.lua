fx_version 'cerulean'
game 'gta5'

lua54 'yes'

name 'z_lumberjack'
author 'zsuite'
description 'Advanced z_lumberjack system'
version '1.0.0'

dependencies { 'z_core' }

shared_scripts {
  '@z_core/shared/import.lua',
  'shared/config.lua'
}

client_scripts {
  'client/main.lua'
}

server_scripts {
  'server/main.lua'
}
