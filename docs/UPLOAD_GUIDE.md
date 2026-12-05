# Инструкция: публикация StudyFlow и сдача лабораторной

## 1. Подготовка

Установите Git с https://git-scm.com/downloads и Python 3.11 или новее с https://www.python.org/downloads/ (на Windows при установке отметьте добавление Python в PATH). Создайте аккаунт GitHub, если его нет. Не публикуйте личные данные и секреты.

Рекомендуемый вариант — файл `StudyFlow-final.bundle`, который сохраняет историю импорта шаблона и разработки. Откройте Git Bash (Windows) или терминал (macOS/Linux) в папке скачанного файла:

```bash
git clone StudyFlow-final.bundle studyflow
cd studyflow
```

Если используете ZIP, распакуйте его и откройте терминал внутри папки `StudyFlow` (там, где README.md). ZIP не содержит Git-историю. В этом варианте перед первым коммитом выполните `git init -b main`.

## 2. Проверьте проект и добавьте собственный вклад

Изучите `studyflow/planner.py`, тесты и два workflow. Используйте свой неперсональный набор учебных заданий или содержательно расширьте приложение; внесите описание фактического личного вклада в README и при необходимости дополните AI_MODELS.md. Не заявляйте о лично выполненной работе, которую сделал ИИ. Сверьте фактические показатели в README и SUBMISSION с выводом новой генерации.

```bash
python -m unittest discover -s tests -v
python -m studyflow plan
python -m studyflow verify
```

На Windows вместо `python` можно использовать `py -3`, на Linux/macOS — `python3`. Откройте `dist/report.html`. Папка `dist` исключена из Git: CI сгенерирует собственный результат.

## 3. Создайте пустой репозиторий

Перейдите на https://github.com/new, выберите имя `studyflow`, видимость Public, не добавляйте README, .gitignore и лицензию (они уже подготовлены или не нужны). Нажмите Create repository. Скопируйте HTTPS-адрес. В командах ниже замените `USERNAME` своим логином.

Если Git не настроен, укажите своё имя и email (можно использовать приватный noreply-адрес из Settings → Emails):

```bash
git config user.name "Your name"
git config user.email "your-email@example.com"
```

Зафиксируйте личные изменения:

```bash
git add .
git commit -m "Customize StudyFlow and validate my scenario"
git branch -M main
```

Если используется bundle, `origin` уже существует. Выполните:

```bash
git remote set-url origin https://github.com/USERNAME/studyflow.git
git push -u origin main
```

Если используется ZIP, вместо `set-url` выполните:

```bash
git remote add origin https://github.com/USERNAME/studyflow.git
git push -u origin main
```

При запросе входа используйте браузерную авторизацию Git Credential Manager (обычно входит в Git for Windows), либо настройте вход через GitHub CLI/SSH. Обычный пароль GitHub для Git по HTTPS не подходит. Не записывайте токены в файлы проекта.

## 4. Проверьте CI

В репозитории на GitHub откройте вкладку Actions. На push в main автоматически запускаются Quality CI и Project CI. Если Actions выключены, проверьте Settings → Actions → General. При необходимости нажмите нужный workflow → Run workflow → main.

Откройте успешный Quality CI: в тестовых jobs на Python 3.11 и 3.13 должны быть 24 теста и сообщение `Exhaustive optimality oracle: 2187 small scheduling scenarios checked`; интеграционная job проверяет отчёт и воспроизводимость. Если изменили тесты, ориентируйтесь на фактическое число. При красном статусе откройте неуспешный шаг, устраните причину и сделайте новый коммит; не отключайте проверку. Опишите реальное замечание и исправление в SUBMISSION.md.

Откройте успешный Project CI: обе jobs `generate` и `consume` должны быть зелёными. В Summary есть показатели, SHA коммита и прямая ссылка `Скачать studyflow-report`. Скачайте ZIP, распакуйте и откройте report.html. Артефакт создаётся самим CI. Для скачивания потребуется вход в GitHub; срок хранения запрошен 90 дней.

## 5. Заполните SUBMISSION.md

Замените OWNER в адресах настоящим логином. Скопируйте URL открытого успешного Quality CI и Project CI (адреса вида `https://github.com/USERNAME/studyflow/actions/runs/123456789`, числа здесь условные). Вставьте прямой URL артефакта из Summary Project CI. Уберите уведомление о незаполненных ссылках. Укажите актуальные показатели проекта и фактическую реакцию на замечания. Сохраните изменения.

```bash
git add SUBMISSION.md README.md AI_MODELS.md
git commit -m "Document verified CI runs and artifact"
git push
```

Этот коммит запустит оба CI ещё раз. Проверьте именно последнюю версию main. Ссылки на конкретные успешные запуски предыдущего коммита остаются валидными для того же кода, если после них изменилась только документация; ссылки на списки workflow показывают и финальный запуск. Не создавайте бесконечный цикл обновления ссылок на каждый новый документационный коммит. Если между указанными запусками и финальной версией изменён код или входные данные, сначала получите новые успешные запуски, затем обновите ссылки и снова проверьте финальную версию.

## 6. Сдача

Проверьте доступ преподавателя к публичному репозиторию, вкладке Actions и результату. Если репозиторий закрытый, заранее пригласите преподавателя. В Moodle откройте задание → Добавить ответ на задание, вставьте ссылку на репозиторий `https://github.com/USERNAME/studyflow` и сохраните/отправьте ответ. Не отправляйте ZIP вместо ссылки. Не меняйте проект после сдачи без согласования с преподавателем.

## Полезные официальные инструкции

- https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github
- https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts
