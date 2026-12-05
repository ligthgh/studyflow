# Навигация для преподавателя — StudyFlow

Документ содержит навигацию по репозиторию, запускам CI и результату автоматизации StudyFlow.

## Репозиторий

- Платформа: GitHub.
- Репозиторий: [ligthgh/studyflow](https://github.com/ligthgh/studyflow).
- Основная ветка: `main`.
- Описание и новый вклад: [README.md](README.md).
- Использованные модели: [AI_MODELS.md](AI_MODELS.md).

## Quality CI (6 баллов)

- Конфигурация: [.github/workflows/01-quality.yml](.github/workflows/01-quality.yml).
- Список запусков: [Все запуски Quality CI](https://github.com/ligthgh/studyflow/actions/workflows/01-quality.yml).
- Конкретный запуск: [Quality CI #47502199862](https://github.com/ligthgh/studyflow/actions/runs/47502199862).
- Проверяются синтаксис, 24 функциональных и негативных теста (включая 2 187 сценариев независимого эталонного перебора), контракт артефакта и воспроизводимость. В логах jobs `unit-tests` и `integration` видны команды и ошибки.
- Локальная реакция на замечания: исправлена проверка лишних полей CSV после обнаружения дефекта; добавлен регрессионный тест. [Свидетельства локальной проверки](docs/LOCAL_VALIDATION.md).

## Project CI (7 баллов)

- Конфигурация: [.github/workflows/02-project.yml](.github/workflows/02-project.yml).
- Список запусков: [Все запуски Project CI](https://github.com/ligthgh/studyflow/actions/workflows/02-project.yml).
- Конкретный запуск: [Project CI #47502199887](https://github.com/ligthgh/studyflow/actions/runs/47502199887).
- Результат: [Скачать артефакт studyflow-report](https://github.com/ligthgh/studyflow/actions/runs/47502199887/artifacts/15924374274).
- Где смотреть: Actions → Project CI → успешный запуск → Summary → Artifacts. Скачать, распаковать и открыть `report.html`; `plan.json` и `schedule.csv` доступны для дополнительной проверки.
- Второй job `consume` скачивает артефакт и проверяет его по входным данным; результат проверки доступен в журнале запуска. Summary содержит вычисленные показатели, SHA коммита и прямую ссылку на артефакт.
- Результат на исходном демонстрационном наборе: 7 заданий, 720 из 930 минут распределены, 210 минут остались, 5 заданий под риском. Фактические показатели удалённого запуска приведены в Summary.

## Идея, вклад и документация

StudyFlow — планировщик учебной нагрузки с учётом дедлайнов, приоритетов и доступного времени. Описание алгоритма, инструкция по локальному запуску и новый вклад приведены в [README.md](README.md). Использование ИИ задекларировано в [AI_MODELS.md](AI_MODELS.md).

## Проверка актуальной версии

- [Последние запуски Quality CI](https://github.com/ligthgh/studyflow/actions/workflows/01-quality.yml).
- [Последние запуски Project CI](https://github.com/ligthgh/studyflow/actions/workflows/02-project.yml).
- Указанные выше конкретные запуски позволяют проверить журналы и результат. Если после них менялась только документация, исходный код и входные данные остаются прежними; актуальный статус ветки `main` можно проверить по спискам запусков.
- Для скачивания артефакта может потребоваться вход в GitHub. Срок хранения в workflow — 90 дней.
