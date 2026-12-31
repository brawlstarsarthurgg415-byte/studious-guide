# Blender Mobile — Full para Android ARM64

Objetivo: entregar uma distribuição Android instalável do **Blender completo**, preservando o núcleo, a interface, os editores, a API Python, os add-ons de importação/exportação e os recursos de produção que a plataforma Android consegue compilar e executar.

## Alvo inicial

- Aparelho de teste: Samsung Galaxy S23+ (SM-S916B), Snapdragon/Adreno 740, Android 17, arm64-v8a.
- Entrada: mouse e teclado USB pelo hub, além de toque.
- Formato principal: APK nativo; projetos .blend devem abrir e salvar normalmente.
- Perfil de compilação: full, nunca lite.

## Base técnica escolhida

- Blender estável: **5.3.0**, lançamento oficial de 10/11/2026.
- Port Android completo de referência: simfeo/blender, tag v5.3.0-android.20261130, commit ee5957e36dc9330f84fa0b8569748f98b05233d9.
- O port de referência já integra a base Android SDL/Vulkan, interface de toque e ajustes para GPUs Adreno 740; a página de lançamento registra testes em Galaxy S23 (não especificamente no S23+).
- Repositório-fonte de referência: https://github.com/simfeo/blender
- Tag de origem: https://github.com/simfeo/blender/releases/tag/v5.3.0-android.20261130

A escolha usa a versão estável pública do Blender e o último hotfix Android estável encontrado para essa base. Builds diárias ou versões em desenvolvimento só serão adotadas depois de uma validação Android equivalente.

## O que significa “Full”

A compilação Android full ativa o máximo do conjunto disponível nessa base: Cycles CPU/Embree e denoising, FFmpeg, USD, MaterialX, OpenVDB, Alembic, LLVM, simulação de fluidos e oceano, path guiding, booleanos Manifold, Draco, PDF export e os add-ons de formatos incluídos no pacote.

O pacote deve preservar, no mínimo, os importadores/exportadores incluídos na fonte para FBX, glTF/GLB, OBJ, BVH e SVG, além dos formatos nativos compilados no Blender. A verificação de APK confere que os add-ons de formato esperados não desapareceram durante o empacotamento.

## Limitações conhecidas da base Android

“Full” não significa paridade absoluta com cada sistema desktop ou cada dispositivo. A configuração Android de referência ainda desativa recursos que não estão integrados nessa base, incluindo Cycles OSL, Jolt, KTX e OpenTimelineIO; também não inclui backends de GPU desktop como CUDA/OptiX/HIP/oneAPI nem OpenXR. Algumas extensões de terceiros não podem ser instaladas diretamente pelo app nessa base: precisam ser incluídas no empacotamento.

Essas ausências ficam registradas em FEATURE_MATRIX.md. O projeto deve tentar recuperar recursos e formatos quando as dependências Android correspondentes estiverem disponíveis, sem ativar uma opção CMake sem biblioteca, sem testes ou apenas para aparentar suporte.

## Construção

O workflow .github/workflows/blender-mobile-full-android.yml compila o perfil full para arm64-v8a a partir da tag fixada, verifica as opções CMake e inspeciona os arquivos internos do APK antes de publicar um artefato de CI. A build usa dependências e toolchain Android indicadas pelo guia da fonte. Não utiliza serviços pagos.

## Critérios de aceitação

- [ ] Compilar e gerar APK full arm64-v8a.
- [ ] Validar manifesto, bibliotecas nativas e payload interno do APK.
- [ ] Confirmar que Cycles, FFmpeg, USD, Alembic, MaterialX, OpenVDB e denoising estão compilados e empacotados.
- [ ] Confirmar add-ons FBX, glTF/GLB, BVH, SVG e suporte OBJ.
- [ ] Instalar e iniciar no Galaxy S23+.
- [ ] Testar mouse, teclado USB, atalhos Blender e toque.
- [ ] Abrir/salvar .blend e testar importação/exportação com arquivos de amostra.
- [ ] Renderizar cena de teste em EEVEE e Cycles.
- [ ] Testar memória, aquecimento, estabilidade e retomada após alternar apps.
- [ ] Criar um mecanismo para incluir extensões adicionais compatíveis, com revisão de licença e testes.

## Licença e integridade

Blender é GPL-3.0-or-later. O APK distribuído precisa acompanhar os avisos de licença e a fonte correspondente às modificações distribuídas. O workflow gera APK de desenvolvimento assinado com chave de debug; não é uma release assinada para distribuição pública.
