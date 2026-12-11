[app]
title = DarkFarm
package.name = darkfarm
package.domain = ai.venice
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0.0
requirements = python3,kivy==2.3.0,requests,urllib3,chardet,idna,certifi,plyer,pyjnius,android
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE,WAKE_LOCK,FOREGROUND_SERVICE,FOREGROUND_SERVICE_DATA_SYNC,POST_NOTIFICATIONS,READ_MEDIA_IMAGES,READ_MEDIA_VIDEO
android.api = 34
android.minapi = 26
android.archs = arm64-v8a
android.allow_backup = False
p4a.bootstrap = sdl2
android.accept_sdk_license = True
android.extra_manifest_application_arguments = ./extra_application_args.xml
