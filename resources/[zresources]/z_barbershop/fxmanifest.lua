fx_version 'cerulean'
game 'gta5'

lua54 'yes'

name 'z_barbershop'
author 'zsuite'
description 'Advanced z_barbershop system'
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
