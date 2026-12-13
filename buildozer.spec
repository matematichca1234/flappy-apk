[app]
title = Flappy Bird
package.name = flappybird
package.domain = org.test
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 0.1
# Жестко фиксируем стабильные версии, чтобы не было конфликтов
requirements = python3==3.10.12,kivy==2.3.0,pyjnius==1.5.0,pygame
orientation = landscape
fullscreen = 1
# Все настройки Android ОБЯЗАТЕЛЬНО в секции [app]
android.api = 21
android.minapi = 21
android.ndk_api = 21
android.accept_sdk_license = True
android.skip_update = True
android.build_tools_version = 33.0.0
