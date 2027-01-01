#!/usr/bin/env bash
set -euo pipefail
export PATH=/usr/bin:/usr/sbin
umask 022
cd -- "$(dirname -- "$0")"
cfg=/boot/grub/grub.cfg
drop=/etc/default/grub.d/95-minflair-edge.cfg
gen=/etc/grub-minflair-edge.d
dest=/boot/grub/themes/minflair-edge-ru
fail(){ echo "$*" >&2; exit 1; }
[[ ${1:-} == --check || ${1:-} == --install ]] || fail 'Используй --check для проверки или --install для установки.'
for cmd in grub-mkconfig grub-script-check awk grep install findmnt; do
    command -v "$cmd" >/dev/null || fail "Не найдена команда $cmd"
done
[[ -d /sys/firmware/efi && -s /boot/vmlinuz-linux && -s /boot/initramfs-linux.img ]] || fail 'Требуются UEFI и стандартное ядро Arch linux.'
[[ -f $cfg && ! -L $cfg && -s /boot/grub/locale/ru.mo ]] || fail 'Проверь /boot/grub и русскую локализацию.'
[[ -x /etc/grub.d/10_linux && -x /etc/grub.d/00_header ]]
grep -q 'default/grub.d/' /usr/bin/grub-mkconfig || fail 'GRUB не поддерживает конфигурацию из grub.d/*.cfg.'
locale -a | grep -ix 'ru_RU.utf8' >/dev/null || fail 'Включи локаль ru_RU.UTF-8.'
for p in "$drop" "$dest" "$gen" /etc/default/grub.d/95-minflair.cfg; do
    [[ ! -e $p && ! -L $p ]] || fail "Путь занят: $p"
done
for f in theme/{dv24.pf2,theme.txt,sky.png,icons/{arch,bios,windows}.png,pick_{c,n,s,w,e,nw,ne,sw,se}.png} menu/{95-minflair.cfg,10_menu}; do
    [[ -s $f && ! -L $f ]] || fail "Нет файла $f"
done
bash -n menu/10_menu
grub-script-check "$cfg"
if [[ $1 == --check ]]; then
    echo 'Базовые проверки прошли. Наличие Windows проверь отдельно.'
    exit 0
fi
(( EUID == 0 )) || fail 'Для установки требуется sudo.'
[[ ! -e /var/lib/pacman/db.lck ]] || fail 'Дождись завершения обновлений.'
if grep -Eq '^[[:space:]]*(set[[:space:]]+superusers|password(_pbkdf2)?)' "$cfg"; then
    fail 'Установка остановлена, в GRUB настроена авторизация.'
fi
backup=$(mktemp -d /var/minflair-grub.XXXXXXXX)
cp -p "$cfg" "$backup/grub.cfg"
echo "Резервная копия: $backup/grub.cfg"
candidate=$(mktemp /boot/grub/.minflair.XXXXXXXX)
cleanup(){
    rm -f -- "$candidate" "$candidate.new" "$drop" "$gen/00_header" "$gen/10_menu"
    for f in theme/*.png theme/*.pf2 theme/icons/*.png theme/LICENSE_DEJAVU theme/theme.txt; do
        rm -f -- "$dest/${f#theme/}"
    done
    rmdir "$gen" "$dest/icons" "$dest" 2>/dev/null || true
    echo 'Установка отменена. Действующее меню сохранено.' >&2
}
trap cleanup EXIT
mkdir -p /etc/default/grub.d "$gen" "$dest/icons"
install -m644 theme/*.png theme/*.pf2 theme/LICENSE_DEJAVU theme/theme.txt "$dest/"
install -m644 theme/icons/*.png "$dest/icons/"
ln -s /etc/grub.d/00_header "$gen/00_header"
install -m755 menu/10_menu "$gen/10_menu"
install -m644 menu/95-minflair.cfg "$drop"
grub-mkconfig -o "$candidate"
grub-script-check "$candidate"
titles=$(sed -nE "s/^[[:space:]]*(menuentry|submenu) '([^']+)'.*/\\2/p" "$candidate")
[[ $titles == $'Arch Linux\nWindows\nBIOS' ]] || fail 'Получилось другое меню.'
grep -Fq '/grub/themes/minflair-edge-ru/theme.txt' "$candidate"
grep -Fq '/EFI/Microsoft/Boot/bootmgfw.efi' "$candidate"
grep -Fq '/initramfs-linux.img' "$candidate"
cmp -s "$backup/grub.cfg" "$cfg" || fail 'Конфигурация изменилась во время установки.'
trap - EXIT
if ! mv -f "$candidate" "$cfg"; then cleanup; exit 1; fi
sync -f /boot
echo 'Minflair Edge установлен.'
