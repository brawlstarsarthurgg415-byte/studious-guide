# Matriz de recursos — Blender Mobile Full

A matriz descreve a base fixada em v5.3.0-android.20261130, não resultados de testes no S23+.

## Ativos no perfil Android FULL

| Recurso | Estado no perfil FULL | Validação planejada |
|---|---|---|
| Modelagem, escultura, UV, rigging, animação | Incluído no núcleo | Abrir cena e editar |
| Python e add-ons embutidos | Incluído no payload | Importar módulos e executar script |
| EEVEE e Workbench | Incluídos na base Android | Viewport e render final |
| Cycles CPU com Embree | Ativado | Render simples e render com denoising |
| FFmpeg | Ativado | Importar/exportar vídeo compatível |
| USD, MaterialX, OpenVDB, Alembic | Ativados | Importar/exportar amostras |
| Fluidos e oceano | Ativados | Cena curta de simulação |
| Path guiding, Manifold, Draco, PDF | Ativados | Testes específicos |
| FBX, glTF/GLB, BVH, SVG | Add-ons de formato presentes na fonte | Importação/exportação round-trip |
| Wavefront OBJ | Opção do perfil ativada | Importação/exportação round-trip |
| Arquivos .blend | Formato nativo do Blender | Abrir, salvar e reabrir |

## Ausências conhecidas na fonte Android fixada

| Recurso | Estado | Motivo conhecido |
|---|---|---|
| Cycles OSL | Desativado | Compilação de bitcode OSL ainda não integrada |
| Jolt Physics | Desativado | Dependência não incluída no conjunto Android |
| KTX | Desativado | Dependência não incluída no conjunto Android |
| OpenTimelineIO | Desativado | Dependência não incluída no conjunto Android |
| OpenXR | Desativado | Backend XR não incluído nesse perfil |
| CUDA / OptiX / HIP / oneAPI | Desativados | Backends de GPU desktop não correspondem ao Android Adreno |
| Extensões externas instaladas pelo próprio app | Limitação da base | A fonte atual exige incluí-las durante o empacotamento |

Esses itens não devem ser anunciados como funcionais. Uma futura alteração só será considerada concluída quando as dependências corretas forem compiladas para Android e houver um teste de importação, exportação ou execução correspondente.

## Formatos adicionais a verificar

A existência de um add-on no código não prova que ele abre qualquer arquivo do mundo real. A matriz de aceitação precisa acumular arquivos de amostra e testes de ida e volta para, pelo menos, FBX, glTF, GLB, OBJ, BVH, SVG, Alembic, USD, PLY e SPZ. STL e outros formatos disponíveis no Blender também devem entrar na bateria de testes conforme forem confirmados no pacote.

Blender não oferece compatibilidade universal com todo formato 3D existente. O objetivo realista é manter todas as opções do Blender que estejam implementadas e compiláveis para Android, além dos add-ons padrão distribuídos nessa versão. Extensões de terceiros precisam ser incluídas separadamente e respeitar suas licenças.

## Compatibilidade no aparelho

O port Android Full de referência registra testes em um Galaxy S23 com Adreno 740. O dispositivo-alvo deste projeto é o S23+; a semelhança de GPU é um bom indício, não uma aprovação automática. Ainda faltam testes no modelo exato, no driver e na versão de Android instalados.
