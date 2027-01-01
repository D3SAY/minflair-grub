# Minflair GRUB

Русское меню GRUB для Arch Linux и Windows в стиле [моего рабочего стола](https://github.com/D3SAY/niri-dots). Тема Edge с розовой звездой, горным пейзажем и тремя пунктами загрузки.

![Minflair Edge в GRUB при 1920 × 1080](docs/preview.png)

| Пункт | Действие |
| --- | --- |
| Arch Linux | Загружает стандартное ядро Arch через 5 секунд или по Enter |
| Windows | Передаёт управление Windows Boot Manager на EFI-разделе |
| BIOS | Открывает настройки UEFI, если прошивка поддерживает эту команду |

![Выделение Windows и BIOS](docs/selection.png)

## Перед установкой

Сборка рассчитана на Arch Linux x86_64 с UEFI, работающим GRUB, ядром `linux`, русской локалью `ru_RU.UTF-8` и одной установкой Windows в режиме UEFI. Основное разрешение — 1920 × 1080. Для выбора используй ↑ и ↓, для запуска — Enter.

**Установщик заменяет всё меню тремя пунктами.** Другие ядра, восстановление, дополнительные ОС, BootNext и пользовательские пункты будут скрыты. Если они нужны или у тебя нестандартная загрузка, используй [только тему](#только-тема). Заранее проверь доступ к резервному способу загрузки.

Снимки сделаны в QEMU. В опубликованной версии GRUB ищет Windows по пути `/EFI/Microsoft/Boot/bootmgfw.efi`. При нескольких копиях Windows Boot Manager может быть выбран другой диск. Проверка синтаксиса не подтверждает запуск Windows на конкретном ПК.

## Установка

```bash
git clone https://github.com/D3SAY/minflair-grub.git
cd minflair-grub
./install.sh --check
```

Проверь, что разделы загрузки смонтированы и Windows доступна через меню UEFI. После успешной проверки выполни

```bash
sudo ./install.sh --install
```

Сохрани путь к резервной копии, который выведет скрипт. Он создаёт отдельную папку с темой и генератором, подключает их через `/etc/default/grub.d/95-minflair-edge.cfg` и проверяет новый конфиг до замены. Записи UEFI, ключи Secure Boot и загрузчик Windows остаются без изменений.

## Только тема

Скопируй каталог `theme` в свободную папку `/boot/grub/themes/minflair-edge-ru`. В `/etc/default/grub` укажи

```sh
GRUB_THEME="/boot/grub/themes/minflair-edge-ru/theme.txt"
GRUB_GFXMODE="1920x1080,2560x1440,auto"
```

Если по умолчанию загружается другая ОС, измени надпись таймера в `theme.txt`. Сохрани копию текущего `grub.cfg`, затем пересобери меню командой `sudo grub-mkconfig -o /boot/grub/grub.cfg`. Этот способ сохраняет стандартные генераторы. Длинные названия могут потребовать более широкого меню.

## Возврат после установки скриптом

Отключи добавленную конфигурацию и проверь стандартное меню перед заменой. Файл с расширением `.disabled` не подключается при генерации.

```bash
sudo mv /etc/default/grub.d/95-minflair-edge.cfg /etc/default/grub.d/95-minflair-edge.disabled
sudo grub-mkconfig -o /boot/grub/grub.cfg.restore
sudo grub-script-check /boot/grub/grub.cfg.restore
sudo grep -E '^[[:space:]]*(menuentry|submenu) ' /boot/grub/grub.cfg.restore
```

Только если проверка прошла и нужные записи на месте, выполни
`sudo mv /boot/grub/grub.cfg.restore /boot/grub/grub.cfg`.
Для возврата к состоянию на момент установки также можно использовать сохранённую копию, если состав ядер и разделов с тех пор не менялся.

## Оформление и источники

- Звезда основана на геометрии [Minflair](https://github.com/t4lentles5/minflair). [Текст GPLv3](art/LICENSE.minflair). В [draw.py](art/draw.py) она адаптирована для статичного фона. Для перерисовки запусти скрипт в пустом каталоге с установленными Pillow, NumPy и Noto Sans.
- Значок BIOS — [Tabler Icons CPU](art/cpu.svg), [лицензия MIT](art/Tabler-Icons.txt). В теме использован растровый вариант с розовой обводкой.
- Шрифт меню — [DejaVu Sans](theme/LICENSE_DEJAVU), преобразованный в PF2 для GRUB.
