# Build do Blender Mobile Full

## Versão fonte

- Repositório upstream: https://github.com/simfeo/blender
- Ref fixada: v5.3.0-android.20261130
- Commit verificado: ee5957e36dc9330f84fa0b8569748f98b05233d9
- Perfil: full
- ABI: arm64-v8a
- Android mínimo: 12 / API 31
- SDK/build-tools: 35 / 35.0.1
- NDK obrigatório da base: 30.0.14904198 (NDK r30 Beta 1)
- Vulkan-Headers: 1.4.341
- Host: Linux x86_64, GCC 14+ ou Clang 17+, CMake 3.26+, Ninja e JDK 17.

O guia detalhado usado para essa receita é build_files/android/BUILDING.md no repositório fonte. O port usa bibliotecas pré-compiladas em submódulos; não é correto trocar o NDK ou ignorar esses submódulos.

## Build local equivalente

Depois de preparar o SDK/NDK e clonar a ref acima:

1. Buscar LFS, lib/linux_x64 e lib/android_arm64 seguindo o BUILDING.md do upstream.
2. Colocar Vulkan-Headers 1.4.341 em ../blender_build_android/lib/vulkan_headers/include.
3. Executar python3 scripts/blender_mobile/check_android_profile.py --source-dir /caminho/para/blender.
4. Dentro do repositório Blender, executar python3 build_files/android/build.py full.
5. Verificar o APK em ../blender_build_android/android_apk_stage_full/blender-full.apk com scripts/blender_mobile/verify_apk.py.

O workflow automatiza essas etapas. É um build grande: o job pode falhar por espaço em disco ou memória do runner gratuito. Nesse caso, o relatório deve registrar a etapa real da falha; não reduzir silenciosamente para Lite.

## Assinatura

O empacotador upstream usa uma chave debug se nenhuma keystore for fornecida. Isso serve para instalar e testar, mas não é uma assinatura estável de release. Para atualizações sem desinstalação, será necessário definir uma keystore persistente e protegida como segredo do repositório, sem guardar a chave no código.
