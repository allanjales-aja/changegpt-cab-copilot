# Guia dos testes do projeto

Os testes ajudam a verificar se regras de risco, formato das avaliações,
catálogos de modelos e integrações continuam funcionando após alterações.
Quando possível, as chamadas externas são simuladas para não depender de
serviços ou consumir créditos.

## Arquivos com testes automatizados

| Arquivo | O que verifica e por que é útil |
|---|---|
| `tests/test_benchmark_service.py` | Confere se o benchmark aprova uma avaliação válida, reprova pontuações fora da faixa esperada e rejeita uma opinião CAB genérica. Também verifica se provedor e modelo ficam registrados. |
| `tests/test_output_format.py` | Valida as seis seções obrigatórias da resposta e exige uma opinião CAB acionável. Evita aceitar respostas incompletas ou com texto substituto, como “Not Available”. |
| `tests/test_puter_model_catalog.py` | Confere a quantidade e unicidade dos modelos Puter, seus rótulos, a seleção aleatória e a ausência dos modelos removidos do catálogo. |
| `tests/test_ollama_service.py` | Verifica a leitura dos modelos instalados, a seleção aleatória e o formato da chamada à API local do Ollama. Também cobre lista vazia e prompt inválido. |
| `tests/test_groq_model_catalog.py` | Confere os modelos Groq escolhidos para o plano gratuito, os rótulos e se a seleção aleatória retorna um modelo do catálogo. |
| `tests/test_groq_service.py` | Simula a API Groq e confere endpoint, autenticação e parâmetros. Verifica chave ausente, prompt vazio, modos de raciocínio econômicos e aviso quando a resposta atinge o limite de tokens. |
| `tests/test_gemini_model_catalog.py` | Confere os IDs Gemini solicitados, seus rótulos e a seleção aleatória. |
| `tests/test_gemini_service.py` | Simula o SDK do Google para verificar o modelo e a configuração enviados; também cobre prompt vazio e ausência de `GOOGLE_API_KEY`. |

## Arquivos de validação usados pela aplicação

Estes módulos contêm funções de regra de negócio usadas pela validação do
framework. Apesar do prefixo `test_`, não têm casos `unittest` próprios:

| Arquivo | Regra que implementa |
|---|---|
| `tests/test_policy_alignment.py` | Exige risco Alto ou Crítico quando a mudança é em Produção e não há rollback. |
| `tests/test_required_sections.py` | Identifica se faltam seções obrigatórias na avaliação. |
| `tests/test_risk_classification.py` | Relaciona faixas de pontuação aos níveis de risco e rejeita pontuações inválidas. |
| `tests/test_scoring_model.py` | Confere se uma pontuação está dentro da faixa esperada para o cenário. |

Essas regras são chamadas por `services/framework_validation_service.py`; a
suíte atual não tem testes automatizados dedicados a cada uma delas.

## Scripts de verificação manual

Os arquivos abaixo também começam com `test_`, mas são scripts, não testes
com afirmações automáticas:

| Arquivo | O que faz |
|---|---|
| `tests/test_embedding_service.py` | Solicita um embedding ao Google e imprime tamanho e tipo do resultado. Precisa de `GOOGLE_API_KEY` e pode consumir a cota da API. |
| `tests/test_semantic_retrieval.py` | Consulta a busca semântica, que gera um embedding e lê o índice local; imprime os trechos encontrados. Precisa de `GOOGLE_API_KEY` e pode consumir cota. |
| `tests/test_vector_store.py` | Lê o vector store local e imprime amostras e dimensões. É uma verificação visual, sem asserções. |

Como o `unittest discover` importa os módulos `test_*.py`, esses três scripts
executam suas operações durante a descoberta. Portanto, rodar a suíte completa
pode chamar a API do Google e requerer `GOOGLE_API_KEY`.

## Arquivos auxiliares

- `tests/build_vector_store.py` cria novamente o índice vetorial a partir dos
  documentos de `knowledge_base`, gerando embeddings pela API do Google. Não é
  descoberto como teste e pode regravar o vector store; execute-o somente quando
  quiser reconstruir esse índice.
- `tests/__init__.py` identifica a pasta como pacote Python; não contém testes.

## Como executar

Na raiz do repositório, rode:

```powershell
python -m unittest discover -s tests -v
```

Os testes das integrações Groq, Gemini e Ollama usam respostas simuladas para
verificar as requisições sem fazer chamadas reais aos respectivos modelos.

## Testes de segurança

A suíte atual cobre validações de entrada e integrações externas, mas não
possui testes dedicados a todas as propriedades de segurança da aplicação.
Antes de liberar uma versão, execute os testes abaixo em ambiente controlado,
usando chaves fictícias ou uma conta externa separada da produção.

| Área | Objetivo do teste | Resultado esperado |
|---|---|---|
| Gestão de segredos | Verificar que `.env`, chaves de API e credenciais não aparecem no repositório ou no código-fonte. | Nenhuma chave real encontrada em arquivos versionados, logs ou mensagens de erro. |
| Configuração | Exibir a interface com `GOOGLE_API_KEY` e `GROQ_API_KEY` ausentes ou vazias. | A aplicação informa a configuração necessária sem revelar valores. |
| Autenticação externa | Executar Groq e Gemini com chave inválida ou revogada. | A falha é tratada como erro de provedor e não quebra a aplicação. |
| Respostas externas | Simular respostas HTTP malformadas, vazias, incompletas e com código de erro. | Nenhum dado inválido é salvo como avaliação nem quebra o parser. |
| Prompt e parâmetros | Enviar título, descrição e campos vazios, muito extensos ou com caracteres especiais. | Os campos obrigatórios são validados; o conteúdo é enviado sem execução de comandos ou HTML ativo. |
| Limitação de requisições | Simular respostas HTTP 429 e tempos de espera excessivos no Groq. | O retry respeita o limite configurado e não mantém chamadas indefinidamente. |
| Ollama local | Verificar modelo inexistente, serviço indisponível e timeout. | O erro é explicado sem detalhes sensíveis do sistema. |
| Logs e dados locais | Revisar avaliações, históricos e benchmark CSV após execução com dados sintéticos. | Dados esperados são persistidos, sem chaves ou credenciais; registros antigos permanecem compatíveis. |
| Dependências | Executar verificação de pacotes vulneráveis e revisar dependências novas. | Nenhuma vulnerabilidade crítica ou alta não justificada é aceita. |
| Interface Streamlit | Tentar enviar entrada HTML, Markdown ou script nos campos de RFC e nos arquivos importados. | O conteúdo não é interpretado como código ou redirecionamento no navegador. |
| Arquivos do servidor | Tentar leitura ou escrita fora dos diretórios `data/` e `evaluation/` por meio de entradas da aplicação. | Nenhuma entrada do usuário controla caminhos arbitrários de arquivo. |

### Verificação de segredos

Antes do merge ou do push, execute uma busca local por padrões de credenciais
e confirme que o `.env` está ignorado pelo Git:

```powershell
git --no-pager grep -n -E "(AIza|gsk_|Bearer [A-Za-z0-9]|API_KEY\s*=)"
git check-ignore -v .env
```

A segunda instrução deve apontar o `.env` para uma regra de `.gitignore`. A
busca também pode retornar nomes de variáveis ou dados fictícios; confira
manualmente se existe algum valor secreto real.

### Verificação de dependências

Com o ambiente virtual ativo, execute:

```powershell
python -m pip install --upgrade pip
python -m pip check
python -m pip install pip-audit
python -m pip_audit -r requirements.txt
```

Se `pip-audit` encontrar vulnerabilidades, registre versão afetada, correção
disponível e impacto antes de atualizar ou ignorar o aviso.

### Revisão periódica automatizada

Quando houver suporte no repositório, automatize pelo menos:

- varredura de segredos em pull requests;
- `python -m pip_audit -r requirements.txt`;
- testes unitários com `python -m pytest -q`;
- testes do serviço Groq com respostas simuladas;
- testes de configuração quando chaves estão ausentes;
- testes de persistência com diretórios temporários.

Não execute varreduras de produção ou testes com dados reais sem autorização
expressa e sem controle da exposição de RFCs, credenciais e resultados.

## Histórico e comparação de benchmarks

Os benchmarks gravam cada cenário por execução e provedor em
`evaluation/benchmark_results/benchmark_history.csv`. A seção **Historical
Analysis** lê esse CSV e apresenta agregados por modelo/provedor, comparação de
níveis de risco entre provedores, conformidade de governança, latência, tokens
e custo estimado. O CSV também pode ser baixado pela interface.

O tempo total medido é registrado como latência; a duração interna do provedor
é incluída quando a API a fornece. Tokens vêm do provedor quando disponíveis;
caso contrário, são estimados pela razão aproximada de caracteres por token
(um token a cada quatro caracteres). Registros antigos não contêm os textos,
medições ou resultados de validação de framework, então esses campos ficam
vazios; a consistência de níveis de risco ainda pode ser comparada pelos níveis
registrados.

Os preços por milhão de tokens devem ser atualizados por modelo em
`evaluation/model_pricing.csv` para estimar custos de provedores em nuvem.
Ollama usa custo de API igual a zero, sem contabilizar hardware ou eletricidade.
Sem taxas configuradas, o custo fica identificado como não precificado, em vez
de apresentar um valor inventado.
