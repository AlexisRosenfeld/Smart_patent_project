# Smart Patent — guide du rapport et des expériences

Projet GenAI de recherche de brevets pour l’innovation horlogère : retrouver les brevets pertinents, puis générer une réponse fondée sur ces documents avec une pipeline RAG.

Ce guide indique **quel fichier lire pour chaque partie du rapport** et **quels fichiers transmettre à ChatGPT selon l’objectif**, en limitant le contexte. Inventaire vérifié le 12 décembre 2026 ; effectifs et tailles correspondent aux fichiers présents, sans réexécution des expériences GPU.

## 1. Par où commencer ?

1. [Consignes et grille d’évaluation](reports/project.md) : rapport de **7–8 pages**, présentation de **20 minutes**, figure de synthèse et lien vers le dépôt attendus.
2. [Rapport final — source LaTeX à rédiger](reports/3_final/smart_patent_report.tex) ; [PDF disponible](reports/3_final/smart_patent_report.pdf) pour la lecture et la mise en page. La synchronisation du PDF avec le source n’a pas été vérifiée.
3. [Benchmark des embeddings](src/embedding_retrieval_benchmark_colab.ipynb), puis [pipeline RAG](src/rag_pipeline.ipynb) pour comprendre les expériences.
4. [Résultats synthétiques du retrieval](datasets/OUTPUT/embedding_benchmark_results/embedding_accuracy_overall.csv) pour commencer l’analyse quantitative.

**Le dossier s’appelle `reports/`, pas `report/`.** Le rapport à compléter est dans `reports/3_final/`. Le dossier racine `final_report/` contient essentiellement des styles et des résidus de compilation, pas la source principale du rapport.

Le rapport actuel est un **brouillon** : motivation rédigée, section de collecte vide, déclaration d’usage des LLM et notes « Job to be done ». La carte suivante associe donc les sections attendues aux sources disponibles ; elle ne suppose pas que ces sections sont déjà écrites.

## 2. Quel fichier pour quelle partie du rapport ?

| Partie à rédiger | Fichiers à regarder | Ce qu’on peut en tirer |
| --- | --- | --- |
| **Motivation et problème** | [Rapport final](reports/3_final/smart_patent_report.tex), [proposition initiale](reports/1_proposal/smart_patent_porposal.tex), [présentation intermédiaire](reports/2_intermediate/intermediate_presentation.tex) | Public visé, innovation horlogère neuchâteloise, recherche de brevets. Distinguer l’ambition initiale des réalisations. |
| **État de l’art** | [Bibliographie](reports/3_final/references.bib), [articles locaux](articles/), références de la présentation intermédiaire | Sources à lire et citer pour les brevets, les embeddings et le RAG. Une entrée bibliographique seule ne prouve pas une affirmation. |
| **Collecte du corpus** | [Présentation intermédiaire](reports/2_intermediate/intermediate_presentation.tex), slides `Data Selection for the Experiment` et `Data Acquisition: Google Patents BigQuery` ; [patent.json](datasets/patent.json) | Requête SQL dans les slides : publications EP, CPC G04, depuis 2015, abstracts anglais. Le champ `description` vient de l’**abstract**, pas du brevet intégral. La proposition décrit aussi une piste EPO historique. |
| **Construction du jeu d’évaluation** | [Génération Qwen32B](src/rag/eval_sets/qwen-32B-generate-dataset.ipynb), [génération Qwen4](src/rag/eval_sets/qwen4b-35b-evalset-llamacpp-kaggle.ipynb), [critique Qwen32B](src/rag/eval_sets/retrieval-critique-qwen32b-kaggle-csv-final.ipynb), [assemblage](src/rag/eval_sets/build_eval_set.ipynb), [jeu consolidé](datasets/retriever_eval/eval_queries_clean.csv) | Prompts, types de requêtes, filtrage, ajout de négatifs et normalisation. Ces notebooks couvrent plusieurs branches ; ils ne constituent pas une chaîne unique prête à exécuter. |
| **Application et architecture** | [Pipeline RAG](src/rag_pipeline.ipynb), sections chargement, retriever, prompts et génération | Titre + abstract → embeddings Nemotron → FAISS → top 5 → prompt → Qwen3. Générateurs configurés : 1.7B, 8B et 14B-AWQ. Source principale pour la figure d’architecture. |
| **Adaptation et variantes** | [Pipeline RAG](src/rag_pipeline.ipynb), sections `Retrieved basic`, `Retrieved with treshold`, `System prompts and prompts preparation` ; [réponses](datasets/answers/) | Prompt basique, prompt avancé, contexte segmenté selon la similarité (> 0,6 ; > 0,3 ; sinon faible). Il s’agit de context/prompt engineering ; aucun entraînement de fine-tuning n’a été identifié dans les notebooks inspectés. |
| **Accélération de l’inférence** | Fonction `generate_with_vllm` de la [pipeline](src/rag_pipeline.ipynb) ; éventuellement [génération Qwen4](src/rag/eval_sets/qwen4b-35b-evalset-llamacpp-kaggle.ipynb) | vLLM, parallélisme sur deux GPU, float16, 14B-AWQ, limites de contexte et de génération. Le GGUF Q4_K_M concerne la création du jeu Qwen4. Ces réglages ne prouvent pas un gain de vitesse mesuré. |
| **Protocole et résultats du retrieval** | [Benchmark](src/embedding_retrieval_benchmark_colab.ipynb), [scores globaux](datasets/OUTPUT/embedding_benchmark_results/embedding_accuracy_overall.csv), [scores par type](datasets/OUTPUT/embedding_benchmark_results/embedding_accuracy_by_query_type.csv) | 7 modèles sur 4 jeux ; Hit@1/5/10, MRR@10 et nDCG@10. Lire `Paths and settings`, `Small metric helper` et `Positive retrieval accuracy` pour expliquer le protocole. |
| **Négatifs et abstention** | [Statistiques des scores négatifs](datasets/OUTPUT/embedding_benchmark_results/embedding_negative_scores.csv), [résultats par requête](datasets/OUTPUT/embedding_benchmark_results/embedding_query_results.csv), benchmark | Les négatifs sont exclus des métriques positives. Les statistiques de similarité ne sont pas une accuracy de rejet. Pour étudier un seuil, utiliser les scores individuels. |
| **Qualité des réponses** | [Réponses basiques](datasets/answers/answers_basic_system_prompt.csv), [avancées](datasets/answers/answers_advanced_system_prompt.csv), [avec seuils](datasets/answers/answers_with_treshold.csv), pipeline | Comparer citations, fidélité au contexte et comportement sur les négatifs. Chaque fichier contient 400 requêtes et 3 colonnes de réponses. Ce sont des sorties brutes, pas des scores de qualité agrégés. |
| **Limites et conclusion** | Résultats précédents, [notes sur les doublons](datasets/description.md), [prototype RAG](src/rag/tests/patent_rag_test.ipynb) | Données synthétiques, validation des négatifs, ambiguïtés d’IDs, troncature des textes, différence entre bon retrieval et bonne réponse. Ne conclure à un gain que si une comparaison le mesure. |
| **Usage des LLM et références** | Sections correspondantes du [rapport](reports/3_final/smart_patent_report.tex), [bibliographie](reports/3_final/references.bib) | Mettre la déclaration en accord avec l’usage réel. Expliquer aussi dans la méthode la génération et la critique des jeux synthétiques par LLM. |

## 3. Carte des données et des résultats

### Données de référence

| Fichier | Contenu constaté | Usage |
| --- | --- | --- |
| [patent.json](datasets/patent.json) | 3 062 enregistrements, environ 2,9 Mio ; `id`, `title`, `description`, `categories`, `publication_date`. Le filtrage des descriptions et la normalisation des IDs du code donnent 2 923 IDs distincts. | Corpus actuel. Quelques exemples suffisent pour expliquer le schéma ; fournir les brevets concernés pour vérifier une réponse. |
| [eval_queries_clean.csv](datasets/retriever_eval/eval_queries_clean.csv) | 6 458 lignes, environ 1,55 Mio ; `eval_set`, `query`, `query_type`, `patent_id`. | Jeu consolidé, utilisé pour l’échantillonnage RAG. |
| [description.md](datasets/description.md) | Notes sur les suffixes, doublons et ensembles d’IDs acceptables. | Comprendre la pertinence. Les chiffres de 1 000 brevets décrivent un ancien état, pas le corpus actuel. |
| [retriever_eval/dump/](datasets/retriever_eval/dump/) | Jeux séparés en CSV/JSONL, dont les quatre CSV nommés dans le benchmark. | Reproduction du benchmark ; ne pas transmettre CSV et JSONL en double. |

Le jeu consolidé contient **5 148 requêtes positives** (`proposal`, `features`, `factoid`) et **1 310 négatives** (`negative_related`, `negative_unrelated`).

| Origine (`eval_set`) | Requêtes |
| --- | ---: |
| `Qwen32B_Gemini` | 3 231 |
| `Gemini_Neon` | 1 200 |
| `Qwen4_35B` | 1 191 |
| `Qwen3_14B` | 836 |

`patent_id = NONE` indique un négatif. Des IDs séparés par `|` indiquent plusieurs brevets acceptables : Hit@k vaut 1 si au moins l’un est retrouvé dans les k premiers. Le code retire les suffixes de publication pour comparer les IDs ; cela ne prouve pas une identité de famille de brevets.

### Fichiers d’expérience clés

| Fichier | Taille indicative / lignes | Pourquoi le consulter ? |
| --- | --- | --- |
| [embedding_accuracy_overall.csv](datasets/OUTPUT/embedding_benchmark_results/embedding_accuracy_overall.csv) | 3 Kio / 28 | **Priorité maximale** : tableau principal, 7 modèles × 4 jeux. |
| [embedding_accuracy_by_query_type.csv](datasets/OUTPUT/embedding_benchmark_results/embedding_accuracy_by_query_type.csv) | 10 Kio / 84 | Différences entre propositions, caractéristiques et questions factuelles. |
| [embedding_negative_scores.csv](datasets/OUTPUT/embedding_benchmark_results/embedding_negative_scores.csv) | 7 Kio / 56 | Statistiques `count`, `mean`, `median`, `min`, `max` des scores négatifs. |
| [embedding_query_results.csv](datasets/OUTPUT/embedding_benchmark_results/embedding_query_results.csv) | 20,9 Mio / 45 206 | Diagnostic fin : classement, IDs, score top 1 et métriques. **Filtrer avant envoi** sauf analyse complète nécessaire. |
| [answers_basic_system_prompt.csv](datasets/answers/answers_basic_system_prompt.csv) | 3,1 Mio / 400 | Référence de génération avec prompt simple. |
| [answers_advanced_system_prompt.csv](datasets/answers/answers_advanced_system_prompt.csv) | 2,7 Mio / 400 | Variante avec consignes avancées. |
| [answers_with_treshold.csv](datasets/answers/answers_with_treshold.csv) | 3,3 Mio / 400 | Variante de pondération du contexte par similarité ; le nom contient bien `treshold`. |

Les CSV de réponses contiennent `answer_qwen3-1.7b`, `answer_qwen3-8b`, `answer_qwen3-14b`, la requête, sa provenance, les IDs attendus et le contexte retrouvé. Le notebook prévoit 20 exemples par couple jeu/type, avec `random_state=42`, soit 400 requêtes. Avant comparaison, aligner les fichiers sur `(eval_set, query_type, query, patent_id)`, pas simplement sur le numéro de ligne.

### Branches historiques ou spécialisées

- [Qwen14b_critique32b_randomGPT](datasets/Qwen14b_critique32b_randomGPT/) : positifs avant/après critique et négatifs. Le CSV combiné contient 3 000 lignes, le filtré 555. À consulter pour documenter le filtrage.
- [Qwen4_35B](datasets/Qwen4_35B/) et [Gemini_Neon](datasets/Gemini_Neon/) : jeux sources de 1 191 et 1 200 requêtes. Le notebook Qwen4 vise 1 200 ; citer l’effectif réellement enregistré.
- [Qwen8b_critique14b_factoid_only](datasets/Qwen8b_critique14b_factoid_only/) et [critique Q/A](src/rag/eval_sets/q-a_critique-simple.ipynb) : branche historique factuelle, utile seulement pour raconter cette étape.
- [patent_rag_test.ipynb](src/rag/tests/patent_rag_test.ipynb) : prototype avec/sans RAG et premiers essais de jugement ; pas la preuve principale du benchmark final.
- [src/build_eval_set.ipynb](src/build_eval_set.ipynb) : ancien assemblage, avec des chemins `datasets/generated/` absents. À distinguer de [src/rag/eval_sets/build_eval_set.ipynb](src/rag/eval_sets/build_eval_set.ipynb).
- [q-a_gen-7b.ipynb](src/rag/eval_sets/q-a_gen-7b.ipynb) : malgré son nom et son commentaire, le code configure Qwen3-32B-AWQ. Le notebook de critique Q/A mentionne 32B en introduction mais configure 14B-AWQ. Citer les configurations effectivement exécutées et leurs sorties.

## 4. Que transmettre au projet ChatGPT ?

### Socle permanent : 5 fichiers légers

1. **Ce [README](README.md)** : carte du projet et limites des preuves.
2. **[reports/project.md](reports/project.md)** : attentes du cours et notation.
3. **[smart_patent_report.tex](reports/3_final/smart_patent_report.tex)** : texte à améliorer et état réel du rapport.
4. **[references.bib](reports/3_final/references.bib)** : références prévues.
5. **[embedding_accuracy_overall.csv](datasets/OUTPUT/embedding_benchmark_results/embedding_accuracy_overall.csv)** : résultats principaux.

Privilégier le `.tex` pour rédiger. Ajouter le PDF pour travailler la mise en page : envoyer systématiquement les deux duplique le contenu. Les tailles indiquées sont des tailles disque, **pas des estimations de tokens**.

### Ajouter uniquement le lot correspondant à l’objectif

| Objectif demandé à ChatGPT | Fichiers à ajouter | Comment limiter le contexte |
| --- | --- | --- |
| **Rédiger la collecte et le dataset** | Slides de collecte du [LaTeX intermédiaire](reports/2_intermediate/intermediate_presentation.tex), [description.md](datasets/description.md), extraits de [patent.json](datasets/patent.json) et du [jeu consolidé](datasets/retriever_eval/eval_queries_clean.csv) | 5–10 brevets et quelques requêtes de chaque type/origine. Conserver les effectifs globaux de ce README ; un extrait ne représente pas le jeu complet. |
| **Expliquer génération et critique des requêtes** | Notebook de [génération Qwen32B](src/rag/eval_sets/qwen-32B-generate-dataset.ipynb) ou [Qwen4](src/rag/eval_sets/qwen4b-35b-evalset-llamacpp-kaggle.ipynb), [critique](src/rag/eval_sets/retrieval-critique-qwen32b-kaggle-csv-final.ipynb), [assemblage](src/rag/eval_sets/build_eval_set.ipynb) | Choisir la branche étudiée ; fournir prompts, critères, configurations et quelques lignes avant/après filtrage. |
| **Rédiger architecture et variantes RAG** | [rag_pipeline.ipynb](src/rag_pipeline.ipynb) | Cellules Markdown et code sans les longues sorties ; quelques réponses seulement si nécessaires. |
| **Analyser les embeddings / préparer des graphiques** | [Benchmark](src/embedding_retrieval_benchmark_colab.ipynb), [scores par type](datasets/OUTPUT/embedding_benchmark_results/embedding_accuracy_by_query_type.csv), [scores négatifs](datasets/OUTPUT/embedding_benchmark_results/embedding_negative_scores.csv) | Les trois petits CSV de résultats suffisent pour les tableaux agrégés. Le notebook explique le protocole et les métriques. |
| **Comprendre un échec / étudier un seuil** | Extrait de [embedding_query_results.csv](datasets/OUTPUT/embedding_benchmark_results/embedding_query_results.csv) et brevets correspondants de [patent.json](datasets/patent.json) | Filtrer par modèle, jeu et type. Pour estimer un seuil, conserver des positifs et des négatifs représentatifs, pas uniquement les erreurs. |
| **Comparer les réponses RAG** | Extraits alignés des [trois CSV de réponses](datasets/answers/), prompts de la [pipeline](src/rag_pipeline.ipynb) | Les mêmes 10–20 requêtes dans les trois variantes, avec IDs, réponses et contexte retrouvé. Couvrir succès, échecs et négatifs. L’analyse de ces extraits reste qualitative. |
| **Rédiger l’accélération** | Fonction `generate_with_vllm` et configuration de la [pipeline](src/rag_pipeline.ipynb) | Ajouter les mesures comparables de temps/mémoire si elles sont produites. Les CSV actuels ne contiennent pas de benchmark agrégé de latence. |
| **Préparer l’oral de 20 minutes** | [Présentation existante](reports/3b_presentation/intermediate_presentation.tex), rapport à jour, petits CSV de résultats et 2–3 exemples RAG | Ajouter le PDF des slides pour leur aspect visuel. Les sources des présentations `2_intermediate` et `3b_presentation` sont actuellement identiques : ne pas envoyer les deux. |
| **Écrire l’état de l’art** | Un ou deux PDF pertinents de [articles](articles/), en complément de la bibliographie | Traiter les articles par sujet, puis intégrer les notes sourcées. Inutile de charger toute la bibliothèque pour une correction de style. |

**À ne pas charger par défaut :** `uv.lock`, styles LaTeX (`.sty`, `.bst`), fichiers de compilation (`.aux`, `.log`, `.blg`, `.bbl`, etc.), corpus complet, CSV détaillé de 20,9 Mio, doublons CSV/JSONL et tous les notebooks historiques.

Pour un notebook, préparer si nécessaire une **copie** avec ses cellules Markdown et code, sans les sorties volumineuses ; préserver l’original. Pour un extrait de données, préciser le fichier source, le filtre et le nombre de lignes retenues. Les extraits suggérés ici ne sont pas des fichiers déjà créés dans le dépôt.

Instruction à joindre aux fichiers :

> Aide-moi à rédiger la section [nom] du rapport Smart Patent en suivant reports/project.md. Appuie-toi sur les fichiers fournis et cite leur nom pour chaque résultat chiffré. Distingue ce qui est implémenté, ce qui a été mesuré et ce qui reste une piste. Signale les preuves manquantes et les incohérences ; n’invente ni expériences, ni gains, ni références. Les extraits servent à illustrer les cas, pas à recalculer des performances globales.

## 5. Points à clarifier avant de finaliser

- **Fine-tuning et baselines externes :** évoqués dans les intentions du rapport, mais les fichiers inspectés ne fournissent pas de preuve d’entraînement ni de comparaison systématique avec GPT/Claude. Les présenter comme perspectives tant que les expériences correspondantes ne sont pas disponibles.
- **Qualité de génération et vitesse :** les réponses sont enregistrées ; leur évaluation comparative et des mesures contrôlées de latence restent à documenter. Les métriques de retrieval ne mesurent pas ces deux aspects.
- **Négatifs :** le notebook Qwen4 précise que les négatifs proches du domaine sont des candidats à valider. Ne pas supposer leur absence de pertinence uniquement parce qu’un LLM les a générés.
- **Traçabilité :** plusieurs chemins et commentaires renvoient à d’anciens jeux. Relever données, configurations et sorties réellement utilisées avant d’affirmer la reproductibilité.
- **Consignes :** le brouillon mentionne `rubric.md`, absent de cet inventaire. Les consignes disponibles sont dans [reports/project.md](reports/project.md).

## 6. Repères pour exécuter les notebooks

Le [README de src](src/README.md) décrit l’installation avec `uv`. Depuis `src/`, `uv sync` utilise [pyproject.toml](src/pyproject.toml) et `uv.lock`. Un [requirements.txt](src/requirements.txt) est disponible. Les notebooks GPU ont aussi leurs cellules d’installation ; l’environnement local ne garantit pas leur exécution immédiate.

- **Benchmark embeddings (Colab)** : adapter `PROJECT_DIR` et `EVAL_DIR`. Le code cherche les quatre CSV directement dans `datasets/retriever_eval/`, mais ils sont actuellement dans `datasets/retriever_eval/dump/`. Il écrit dans `datasets/retriever_results/` ; les résultats archivés sont dans `datasets/OUTPUT/embedding_benchmark_results/`.
- **Pipeline RAG (Kaggle)** : adapter les chemins `/kaggle/input/...` et `/kaggle/working/...`. vLLM est configuré pour deux GPU. Le dernier export cible `answers_with_treshold.csv` : vérifier la sélection des prompts et le nom de sortie pour reproduire chaque variante.
- **Assemblage des jeux** : vérifier chemins et jeu sélectionné. La configuration Gemini du notebook d’assemblage utilise notamment une casse différente du nom du CSV présent.

## 7. Notes initiales du groupe

L’ancien README est conservé intégralement dans [docs/idees_initiales.md](docs/idees_initiales.md) : idées, liens, modèles envisagés et TODO historiques. Ses chiffres et cases cochées ne remplacent pas les résultats archivés dans `datasets/OUTPUT/`.
