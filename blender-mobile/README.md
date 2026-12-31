# Blender Mobile — Android ARM64

Projeto experimental para estudar e construir uma versão instalável do Blender para Android, mantendo o Blender real como núcleo (não um modelador 3D refeito do zero).

## Objetivo

Produzir um APK Android para celulares ARM64 com:
- interface Blender adaptada ao uso em tela pequena;
- suporte a mouse e teclado USB/Bluetooth;
- suporte a toque sem remover os fluxos tradicionais do Blender;
- abertura e gravação de arquivos .blend;
- viewport 3D e ferramentas de modelagem;
- renderização local quando suportada pelo dispositivo;
- diagnóstico claro de compatibilidade de GPU, Vulkan, memória e armazenamento.

## Dispositivo-alvo inicial

Samsung Galaxy S23+ (SM-S916B), Android 17, arquitetura arm64. O modelo é tratado como alvo de teste, não como dispositivo já validado. A compatibilidade gráfica precisa ser medida no aparelho; não presumir que suporte a Vulkan significa que todos os recursos do Blender funcionarão.

## Estratégia técnica

1. Acompanhar a implementação Android upstream do Blender e suas instruções de build.
2. Manter o Blender como aplicação nativa empacotada em APK; evitar substituir seu núcleo por uma interface web ou por um visualizador simplificado.
3. Começar com uma build de desenvolvimento ARM64 e validar inicialização, viewport, entrada USB, abrir/salvar .blend e uma cena pequena.
4. Só depois trabalhar em ajustes próprios de interface para celular, atalhos, barras recolhíveis e controles de toque.
5. Manter builds e testes separados da produção da animação.

## Restrições e honestidade do projeto

- Este repositório ainda não contém um APK funcional.
- Uma branch e um workflow não significam que o Blender já foi compilado.
- A compilação completa do Blender e de suas dependências Android é pesada; deve ser feita em ambiente de build adequado, não presumida como viável no próprio celular.
- O port Android upstream e os ports comunitários são experimentais; compatibilidade e desempenho variam por aparelho e driver.
- Não prometer Eevee, Cycles, áudio, simulações ou todos os formatos antes de testar cada recurso no S23+.
- Preservar a licença GPL e incluir os avisos/código-fonte correspondentes ao Blender e às modificações distribuídas.

## Marcos

- [ ] Registrar toolchain Android/NDK/CMake/Gradle exigida pelo branch Android upstream.
- [ ] Preparar build ARM64 reproduzível em CI.
- [ ] Gerar primeiro APK de desenvolvimento.
- [ ] Validar instalação e inicialização no Galaxy S23+.
- [ ] Validar mouse e teclado USB via hub.
- [ ] Validar viewport, abrir/salvar .blend e render de teste.
- [ ] Avaliar ajustes específicos para tela de celular.

## Referências técnicas

- Blender Android platform work: https://projects.blender.org/blender/blender/pulls/164188
- Blender on Tablet — path to release: https://code.blender.org/2026/11/tablet-path-to-release/
- Android build notes and upstream progress: https://projects.blender.org/blender/blender/src/branch/android
