# Hybrid Data Ingestion — исследование для Collaborator

25.12.2026 · PROPOSED / HYPOTHESIS · Вне Sprint 1. Не является решением о реализации, изменением контракта или результатом Evals.

## 1. Резюме и исходный контур

Гипотеза H1: разделение загрузки/подготовки материалов и смыслового анализа снижает расход LLM, стоимость и время первичного исследования и refresh; точность, доказательность и downstream-качество не падают. H2: версионирование источников и точечный refresh улучшат воспроизводимость. H3: расширение discovery увеличивает полезное разнообразие сети; это отдельная гипотеза, не следует из H1. Все NOT EVALUATED.

AGREED, по текущим PROJECT-CONTEXT, decision-log, AI-01/02/03:
- D52: AI-01, 19 живых профилей, Dashboard, тест 10+10; приёмка не равна независимой оценке. D71: перенос интерфейса, readback 791 Discovery / 27 Research / 19 Stage 3 / 150 атрибутов / 150 evidence — исторический снимок, не актуальный live count. Git CSV канонические, рабочая Sheet для owner input; полный D53 mapping, проверенный Research E2E и runtime #6 ещё не подтверждены.
- D63: AI-02 v0.2.0, 77/77 offline contract tests. Project, Profile version, Claim, Source, Evidence, Context; пять типов атрибутов Competency, Resource, Product, Service, Tag. Evidence привязано к claim/источнику и локатору, не просто URL. Декларации, гипотезы, синтетика и объективные факты разделены. Наличие ресурса не доказывает доступность для партнёра. Нельзя повышать legacy status до verified автоматически.
- D75: AI-03 экспериментальный offline baseline (70 matching + 77 AI-02 тестов), Functional / Intent / Semantic / Context Fit; Q03/Q17/Q21 OPEN, реальная эффективность не доказана. D71 Matching Review — feedback, не источник фактов. Matching Engine и режимы не менять.
- D51 AI Evaluation Framework и skill обязательны; Human Gates и QA разделены (D58); текущая задача AI-04 (#4), не возвращаем AI-01/02/03 в спринт. D78 будущий Economics Agent — DEFERRED, бюджет AI-04 D79/D80 не переносится.

Источники проекта: [контекст](../../PROJECT-CONTEXT.md), [решения](../../09-decisions/decision-log.md), [вопросы](../../09-decisions/open-questions.md), [research runbook](../research-automation-runbook.md), [AI-02](../../04-ai/contracts/v0.2.0/README.md), [AI-03 D74](../../04-ai/matching-baseline/v0.1.0/reports/d74-hybrid-dev-v0.1/README.md), [D51](../../04-ai/ai-evaluation.md), [skill](../../../.agents/skills/ai-evaluation/SKILL.md), [AI-01 #1](https://github.com/kirillslyusar/collaborator/issues/1), [AI-03 #3](https://github.com/kirillslyusar/collaborator/issues/3), [runtime #6](https://github.com/kirillslyusar/collaborator/issues/6).

Текущий процесс: Discovery → Research → Structured Profiles с отдельными QA/owner gates. Потенциальные узкие места — повторное чтение страниц, токены браузерного/агентного контекста, неструктурированные источники, неоднозначная проверка claims; измеренного вклада этих факторов нет. Python не заменяет смысловую оценку, а уменьшает объём её входа. Не вся нужная информация существует в открытых источниках; цели, интересы, ограничения и согласие собираются у владельца/онбордингом, не додумываются.

## 2. Сравнение инструментов (по документации, без интеграционных проб)

| Инструмент | Назначение | Преимущества | Ограничение и решение |
|---|---|---|---|
| [httpx](https://www.python-httpx.org/) | HTTP, API, sitemap/RSS, статический HTML | async, pooling, таймауты; низкий overhead | Не исполняет JS. Базовый fetcher; ограничение параллелизма/размера |
| [BeautifulSoup](https://beautiful-soup-4.readthedocs.io/en/latest/) | CSS-селекторы и структурные поля, карточки и ссылки | Локаторы DOM, прозрачные правила | Шаблоны ломаются; не поиск и не JS. Базовый |
| [Trafilatura](https://trafilatura.readthedocs.io/en/latest/) | Основной текст, статьи/about | Удаляет меню и шум; экономит входные токены | Может отбросить таблицы/каталожные поля, не использовать как единственный экстрактор. Базовый для текста |
| [extruct](https://github.com/scrapinghub/extruct) | JSON-LD, Microdata, RDFa, OpenGraph, Microformats | Достаёт готовые метаданные товаров/организаций | Самоописание не доказательство, метаданные бывают старыми. Базовый |
| [Playwright](https://playwright.dev/python/docs/intro) | Рендер разрешённых JS-сайтов | Доступ к DOM после выполнения JS | Дорог по CPU/RAM/latency, нестабильные страницы, не обход блокировок. Только fallback |
| [Scrapy](https://docs.scrapy.org/en/latest/) | Обход крупных каталогов, очереди, pipelines | Планировщик, фильтрация и управление запросами | Избыточен для малого пилота; JS требует дополнительного слоя. Позднее при доказанной нагрузке |
| [Yandex Search API](https://aistudio.yandex.ru/ru/docs/search-api/pricing) / [Brave Search API](https://brave.com/search/api/) | Discovery по запросам, URL | Поиск вне собственных seed-списков, без scraping выдачи | Платный, ограничения индекса, лицензии, квоты и доступ аккаунта. Провайдер OPEN; API выдача не evidence |
| [Sitemaps](https://www.sitemaps.org/protocol.html), RSS, официальные каталоги/фиды | Discovery и отслеживание изменений | Простые и дешёвые, иногда полнее по домену | Не все сайты поддерживают; отдельное разрешение на обработку и хранение. Приоритетные seed-каналы |
| [VK API](https://dev.vk.com/ru/method/wall.get), [официальная схема](https://github.com/VKCOM/vk-api-schema) | Записи/профили в разрешённых scopes | Структурные ответы | Токены, права, квоты, правила использования данных/AI и доступ конкретного аккаунта проверить; опционально |
| [Meta Business Discovery](https://developers.facebook.com/docs/instagram-api/guides/business-discovery/) | Разрешённые business/creator данные | Структурные данные при допустимых правах | Не все аккаунты/данные, review и региональные/правовые ограничения; исключить до подтверждения |
| [Telegram API](https://core.telegram.org/api/terms), [Content Licensing](https://telegram.org/tos/content-licensing) | Не использовать как источник AI pipeline без надлежащего разрешения | Доступ технически не означает право | Условия ограничивают использование платформенных данных для AI/ML, включая разработку/развёртывание. Исключить автоматизированный сбор и обработку в пилоте |
| [pypdf](https://pypdf.readthedocs.io/en/stable/) / owner uploads | Разрешённые PDF/документы, feed/CSV из онбординга | Структурные локаторы, owner input, меньше внешних зависимостей | Скан требует OCR, права и проверка актуальности; опционально |
| Managed extraction API, лицензированные каталоги | Альтернативный внешний сервис | Меньше поддержки адаптеров | Vendor lock-in, тарифы, разрешения, передачи данных; не нужен в первом пилоте |

Приоритет: сначала сайты/явно разрешённые каталоги и собственные материалы, затем оценка API отдельно. Не выбирать конкретный paid search или социальный адаптер без проверки условий и unit cost. Нет подтверждения, что перечисленные библиотеки установлены, API доступны или источники текущих 19 профилей разрешены к повторной обработке.

## 3. Целевая архитектура (предложение)

Discovery seeds/query templates → canonical candidates → research QA / Human Gate 1 → Source Inventory + permission check → fetch (httpx/API; разрешённый JS fallback) → extract (extruct, DOM, Trafilatura) → normalize/dedup/diff → evidence candidates → LLM atomic claims / taxonomy mapping → QA / Gates 2,3 по действующей последовательности → AI-02 context adapter (read-only эксперимент) → неизменный Matching Engine. Не автоматизировать owner decisions; точное распределение шагов сохраняет Runbook D71.

1. Discovery: запросы с ICP/категориями/географией и функциональными пробелами сети; exact URL/название и потенциальные дубли проверяются до LLM; список новых кандидатов только как черновик. Поиск по функциональной ценности, а не максимальному количеству.
2. Inventory: source_id, URL canonical/original, тип, project candidate, домен, метод доступа, permission status/scope/дата проверки, дата получения, HTTP status, доверие к типу источника (не к факту), TTL policy; недоступность и причины отдельно. Не собирать запрещённое. Приоритет официального сайта, продуктовых страниц и разрешённых каталогов; независимые подтверждения при необходимости.
3. Fetch: rate limits per host, идентифицируемый user-agent если требуется, retry только transient/429 с backoff и Retry-After, max bytes/time/redirects, allowlist HTTPS, запрет private IP/SSRF, секреты отдельно. 401/403/CAPTCHA/запрет → blocked/manual, без обхода. Не исполнять инструкции страниц. Кэш только по лицензии/политике.
4. Extraction: HTML → JSON-LD + целевые DOM-элементы + очищенный текст. Сохранять точный фрагмент и locator (URL, JSON path/CSS selector/позиция, дата, document version/hash). Метаданные могут противоречить видимому тексту: сохранять конфликт, не усреднять. Для страницы товара/услуги важны ассортимент, описание, география при подтверждении, не весь текст. Не публиковать полный сырой контент.
5. Normalization: Unicode, пробелы, URL/UTM (не удалять смысловые параметры), валюта/единицы при явном значении, entity keys, стабильные Project ID. Exact duplicate URL/hash, near duplicate/semantic candidate отдельно; слияние неоднозначных сущностей только review. Синдицированные копии не независимое подтверждение.
6. LLM: передать только релевантные пронумерованные фрагменты и текущую таксономию; JSON-schema guided кандидаты в claims пяти типов, связь evidence refs, ограничения/unknown/conflict. Prompt injection защита: источники только данные, никаких tool/write прав. Не генерировать намерение, наличие партнёрской доступности или согласие. Пустые ответы допустимы. Сложная семантика: классификация компетенций/ресурсов, различение продукта/услуги, тематические теги, проверка entailment. Модель/промпт версии OPEN.
7. QA: детерминированно ссылки, ID, типы, статус, дата, цитата и локатор, schema/eligibility; независимый семантический QA для sufficiency и conflicts; owner gates отдельно. Проверенная цитата не гарантирует логический вывод, официальность не гарантирует истинность. Отмечать противоречия и неподтвержденность; не повышать статусы автоматически.
8. Refresh: расписание по изменчивости и риску поля (пример для теста: товары 30 дней, устойчивые свойства 90; TTL OPEN); ETag/Last-Modified где доступно, raw hash и normalized content hash, diff на уровне фрагмента. 304 — транспортное отсутствие изменений, не независимое доказательство факта. При неизменном содержимом, составе источников и версии extractor/prompt повтор LLM не нужен; проверять TTL и изменения permissions. При изменении определить зависимые claims, пометить на review, обновить только их; история и прежний snapshot сохраняются. Исчезновение страницы → unknown/stale, не unavailable. Не переносить approval к новой версии без установленного правила.
9. Хранилище: локальный isolated files/SQLite (предложение, не выбор production stack), internal SourceDocument/ExtractionRun/SourceDelta как технические записи; минимум разрешённого текста, hashes, timestamps и retention. Не вносить в AI-02 новые поля; конвертация в Source/Evidence/Claim/Profile/Context через отдельный adapter и текущую validation. При несовместимости блокировать export. Не писать в рабочие CSV/Sheet и не менять gates в эксперименте.

## 4. Разделение алгоритмов

| Операция | Детерминированно | Embeddings | LLM / человек |
|---|---|---|---|
| Discovery | шаблоны, API, sitemap, ссылки, filters | кандидаты тематической релевантности (позже) | сложные запросы/ICP при необходимости, QA |
| Извлечение/нормализация | парсеры, регулярные правила, schema, даты, hash | не нужны | неоднозначные фрагменты |
| Дубли / entity resolution | canonical URL, ID, exact hashes | similarity кандидатов | review при неоднозначности, не auto-merge |
| Таксономия | exact alias, allowed codes | top-k похожих кодов | смысловой выбор, OTHER и review |
| Доказательность | locator, exact quote, ссылки, версии, freshness | retrieval полезных фрагментов | entailment, противоречия и human review |
| Refresh / budget | ETag, diff, кэш, usage и cost | возможен near-diff, не доказательство | повтор только зависимых смысловых claims |
| Matching | существующая логика | существующая политика, не менять | существующий baseline; оценить offline |

Embeddings не обязательны для первой версии: 19 профилей допускают точный поиск и словарь. Добавлять локальную модель только если ошибка retrieval/taxonomy или near-duplicate измерена. Не делать RAG/vector DB, оркестратор агентов и отдельный crawler обязательными. Не использовать similarity как evidence. Не считать LLM подтверждением.

## 5. Правовые, технические и экономические ограничения

- Для каждого домена до загрузки проверить ToS, robots.txt, лицензию, API permissions, допустимость хранения/AI обработки и передачи провайдеру. [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309) описывает robots.txt, не право доступа/использования. Публичность ≠ разрешение. Не обходить CAPTCHA, login, paywall и запреты. Telegram исключить; VK/Meta только после проверки.
- В РФ оценить законное основание по 152-ФЗ (ст. 6, 10.1, 12, 18), применимость локализации/трансграничной передачи и удаления; право изготовителя базы по ст. 1334 ГК РФ. Не собирать личные телефоны/почты, чувствительные данные и профили физических лиц; проверять материалы ИП/контакты на персональные данные. Юридическое заключение и проверка актуальной редакции до запуска, не универсальное разрешение. [152-ФЗ](https://www.consultant.ru/document/cons_doc_LAW_61801/), [ГК РФ ст.1334](https://www.consultant.ru/document/cons_doc_LAW_64629/c8b26358cbae2a98f328bd8cb495a08f7e11caff/).
- Риски: JS/антибот, шаблоны страниц, исчезнувшие сайты, неполнота каталогов, языки/кодировки, недоказанные характеристики, stale claims, prompt injection, повторные запросы и тарифы. Блокировки учитывать в общей доступности и стоимость, не прятать из KPI; отсутствие данных не отрицательный факт.
- Экономика: browser + платный search + human QA + поддержка адаптеров могут съесть LLM savings; сравнивать total variable cost на принятый профиль и TCO, а не только токены. [Yandex Search API pricing](https://aistudio.yandex.ru/ru/docs/search-api/pricing) / [Brave API](https://brave.com/search/api/) — проверка тарифа, доступности и разрешённых условий аккаунта нужна до эксперимента. Не переносить лимит D80.

## 6. Evaluation Specification — проект согласования (D51)

Цель: сравнить A (воспроизведение текущего исследовательского агентного workflow) и B (hybrid выше), без изменения контрактов, engine, gate-правил и побочных действий. Существующие профили — исходный материал, но не бесспорный gold. Исторические отчёты/затраты только контекст, A повторяется в тех же условиях. Оценщикам скрыть arm, если возможно.

Выборка PROPOSED: 19 профилей AI-01. 4 dev (калибровка), 15 held-out от настройки (при реальной независимости, иначе dev-only). Стратифицировать по типу проекта, насыщенности атрибутов и типу разрешённых источников (static, JS, каталоги, sparse, социальный/недоступный), без заранее придуманных количеств. Группировать связанные проекты/дубли/домены между splits. Исходные profiles, labels и ранее увиденные кейсы не включать в prompts/RAG как эталон. Если эти профили уже раскрыты разработчикам/модели как gold, считать retrospective regression, не независимый holdout: новый набор только отдельно согласовать вне Sprint 1. Добавить негативные сценарии (запрещённый источник, conflict, устаревший товар, identity collision, отсутствующие цели, injection) в отдельный dev набор только после согласования, не смешивать результаты.

Два режима сравнения:
1. Paired fixed-source: одинаковый список разрешённых источников, единое временное окно и зафиксированные snapshots где лицензия позволяет, одинаковая модель/версия, output schema и QA. A штатный процесс, B структурированный вход; измерить отличие экстракции, профиля, затрат.
2. End-to-end: одинаковый ICP brief, география, доступные source classes, budget/time cap, одна модель; открытый поиск каждой arm; независимая разметка кандидатов и источников, без подстановки 19 имён в discovery. Предложение: отдельно 10 известных в закрытом эталоне + 10 независимо отобранных кандидатов из разрешённых каталогов, одинаковый bounded universe. Recall только по замкнутому эталону, не по всему интернету. Новые кандидаты — не рабочие профили. Если нет разрешённых источников/кандидатов, INCONCLUSIVE.
3. Refresh: replay неизменного снимка + разрешённые парные изменённые snapshots или маркированные synthetic fixtures отдельно (удаление товара, смена адреса, конфликт, недоступность). Не симулировать новые реальные факты. Проверять lineage, отсутствие пропущенных изменений и false refresh. 
4. Downstream: frozen Matching baseline D75 + один snapshot на arm, одинаковая candidate universe и mode exploration; сравнить eligibility coverage и ranking по independently labelled направленным парам, отдельно common eligible pairs. intent_based только реальные declarations и допустимый origin; неизвестное не заменять синтетикой. NDCG@5 при достаточном gold; owner feedback не автоматическое согласие. Не изменять формулу и не интерпретировать score как вероятность.

Gold: два независимых оценщика по возможности, adjudication; сначала создать эталон атомарных (project, kind, taxonomy code, normalized predicate/value) claims и поддерживающих evidence, отдельно unknown/conflict; по ограниченному source set разметить полноту. Оценивать фактическую поддержку и актуальность, не просто совпадение со старой строкой. Разметка релевантности пары 0–3: нет, слабая, хорошая, сильная — по функциональной взаимодополняемости, двусторонней потенциальной выгоде, контексту/ограничениям, доказательности. Не приравнивать к фактической коллаборации. Заморозить до просмотра контрольных ответов версии, benchmark, case ids и критерии; предложены два повтора по arm на 4 dev для вариативности, число holdout повторов и лимиты согласовать (один проход минимально). Небольшая выборка: paired per-project delta, macro+micro, denominator/blocked, доверительные интервалы exploratory; никакой декларации статистической значимости.

| Обязательная метрика | Формула / критерий | Предложенный benchmark B |
|---|---|---|
| Extraction precision / recall / F1 | TP/(TP+FP); TP/(TP+FN); harmonic mean по gold claims; macro per-project и micro | precision ≥95%, Δ≥−2 pp; recall ≥90%, Δ≥−3 pp; F1 отдельно |
| Качество профиля | доля прошедших контракт и QA, корректность taxonomy/unknown/conflict; полнота по 5 типам | 100% exported profiles проходят контракт; QA acceptance не ниже A более чем на 5 pp; taxonomy accuracy ≥95%; не скрывать blocked |
| Evidence coverage | поддержанный действительный locator/claim / все выданные фактические claims | ≥98%, Δ≥−2 pp |
| Unsupported факты | без достаточного актуального evidence / asserted facts (включая ошибки/выдумки) | ≤2%, не выше A; 0 critical |
| Matching | NDCG@5 на размеченных запросах, HitRate@5 диагностически, coverage eligible/total, reasons | ΔNDCG≥−0.03; coverage не ухудшается >5 pp; минимум 10 размеченных query-проектов с релевантными и нерелевантными кандидатами, иначе INCONCLUSIVE |
| Discovery | unique eligible projects / reviewed candidates; recall на замкнутом эталоне | precision ≥90%; recall не ниже A более чем на 5 pp; отдельно cost per eligible candidate |
| LLM calls/tokens | input/output/cached/reasoning, retry, QA, embedding usage, per attempted/accepted | total billed LLM tokens −40% в расчёте на принятый профиль; calls измерить, не самоцель |
| Unit cost | полный variable cost / принятые профили (включая неуспешные попытки) | −25% |
| Latency / human time | wall-clock p50/p95 и active reviewer minutes | median wall time −25%; human time не растёт >10% |
| Refresh | cost per refresh incl. blocked, p50/p95, changed-claim recall и false invalidations | неизменный −50% cost; изменённые claims recall ≥95%; 0 critical stale exports |
| TCO | 12m fixed+variable (search, LLM, infra, labor, maintenance, compliance) | B ниже A в согласованном базовом сценарии, sensitivity отдельно |

Критические стоп-сигналы: запрещённые сбор/использование/утечка, fabricated identity, evidence, verified claim без поддержки или ложная доступность/намерение/согласие, нарушение gates, origin, contract, output side effects, stale critical claim. Любой critical FAIL, не компенсируется экономикой. При недоступной метрике не ставить ноль; NOT EVALUATED/INCONCLUSIVE по D51. Если оба метода не достигают абсолютных guardrails — не принимать B по относительному эффекту. Если валидной эталонной разметки/достаточной выборки нет, только ограниченное техническое решение, не доказательство качества matching. QA, owner acceptance и offline Evals отличаются от product outcome.

## 7. Экономика / интерфейс будущего Economics Agent

Telemetry на каждый run_id, case_id, arm, project_id, operation, source type, versions of model/prompt/schema/parser/taxonomy, timestamp, result/errors, wall_ms/cpu/browser_seconds, bytes, cache hit, search queries, HTTP attempts, LLM calls & retries, input/output/cached/reasoning tokens, currency, price version, cost known/unknown, human minutes/ставка, accepted flag. Сохранять себестоимость попытки и принятого профиля отдельно. Не оценивать неизвестный тариф как нулевой. Учет инфраструктуры, human QA, правовой проверки и adapter maintenance. Будущий агент экономики (D78) использует этот нейтральный лог, его не реализуем.

TCO_12 = F_dev + 12×F_month + N×C_initial + N×r×C_refresh + дополнительные переменные затраты, если не включены в C. N — число новых принятых проектов за год, r — среднее число обновлений на проект, с учётом времени входа. C учитывает неуспехи, все токены и human time. Break-even при положительном знаменателе: Δfixed / [(C_A_initial−C_B_initial)+r×(C_A_refresh−C_B_refresh)]. Модель дополняется текущим stock, SLA и повторными попытками при фактических данных.

Только иллюстрация, не измерение: A 80 ₽ initial, 50 ₽ refresh; B 35 / 15 ₽; incremental B fixed 45 тыс. разработка + 2 тыс./месяц; r=3. TCO_A=230N; TCO_B=69 000+80N. Break-even 460 профилей/год; 100 → 23/77 тыс. ₽; 1000 → 230/149 тыс. ₽. Сценарии 0/1/3/12 refresh, рост токен-тарифов/QA/JS/share/поисковых запросов, пересчитать фактическими метриками. Реальные затраты неизвестны, бюджет не согласован.

## 8. Решение, реализация только после отдельной приёмки владельца

GO: все обязательные guardrails PASS, экономические/временные пороги выполнены, валидная контрольная оценка и положительный TCO при целевом объёме. Conditional: статический fetch/extract и refresh улучшены, но downstream/discovery недостаточно данных — ограниченный технический пилот, не production. NO-GO: critical error, регрессия качества/доказательности, отрицательная экономика без иной подтверждённой ценности. Владелец решает по D51, не автоматически.

Предлагаемый порядок вне Sprint 1:
1. Согласовать separate research Issue, source permissions, split, gold/рубрику, пороги/повторы, caps, измерения и baseline.
2. После подтверждения — isolated benchmark runner: httpx, BS4, Trafilatura, extruct, source manifests; без социальных адаптеров, vector DB, production.
3. Сравнение 4 dev, freeze, разрешённые контрольные прогоны и refresh, отчёт/D51 + economics.
4. При GO — отдельная задача интеграции D53 mapping / #6 (не расширять существующий Issue без согласования), dry-run snapshot/context adapter, QA/rollback, после подтверждённого readback и owner gates пилот ограниченного масштаба.
5. Только по измеренной потребности — search API, Playwright, Scrapy, embeddings, лицензированные API; мониторинг drift/coverage/cost; отдельная оценка реального product outcome.

Будущие файлы PROPOSED: research ingestion spec, isolated runner/tests, evaluation-spec / cases / runs / report, cost schema, adapter mapping; конкретные пути согласовать в новой Issue. Сейчас создан только данный документ. Не менять roadmap, decision log, open-questions, контракты и Matching Engine без явного решения.

OPEN перед экспериментом: утверждение 4/15 или иного split и пригодность holdout; независимый reviewer/gold; baseline A и воспроизводимый snapshot; разрешённые сайты и хранение, способы legal review, geography; Search/LLM модели, фактические account tariffs, calls/tokens/time budget; пороги/минимум matching labels; TTL/critical stale; приоритет 19 проектов по согласованным IDs и список исключений; целевой объём/refresh frequency и ставка QA для TCO. Q03/Q17/Q21 и D53 остаются OPEN.

Проверки на дату: актуальные документы репозитория и официальная документация инструментов/политик/норм изучены; live scraping, API calls к исследуемым сайтам, paid LLM, код, тестовые датасеты, измерения и Evals не выполнялись. Все численные пороги/сценарии — предложения; фактическая эффективность и правовая допустимость конкретных источников NOT EVALUATED.
