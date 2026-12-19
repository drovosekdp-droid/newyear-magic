#!/bin/bash
set -e

PKG_NAME="newyear-magic"
VERSION="1.6"
BUILD_DIR=$(mktemp -d)

echo "📦 Подготовка структуры репозитория..."
mkdir -p src/bin src/share src/applications

cat << 'GITEOF' > .gitignore
*.deb
build/
__pycache__/
*.pyc
GITEOF

if [ ! -f "src/share/elka.gif" ]; then
    if [ -f "/usr/share/newyear-magic/elka.gif" ]; then
        cp /usr/share/newyear-magic/elka.gif src/share/elka.gif
    else
        echo "⚠️ Файл elka.gif не найден!"
        rm -rf "$BUILD_DIR"
        exit 1
    fi
fi

for f in newyear-tree newyear-garland newyear-snow newyear-toggle; do
    if [ ! -f "src/bin/$f" ] && [ -f "/usr/local/bin/$f" ]; then
        cp "/usr/local/bin/$f" "src/bin/$f"
    fi
done

if [ ! -f "src/applications/newyear-magic.desktop" ] && [ -f "/usr/share/applications/newyear-magic.desktop" ]; then
    cp /usr/share/applications/newyear-magic.desktop src/applications/
fi

echo "🔨 Сборка пакета ${PKG_NAME}_${VERSION}_all.deb..."

mkdir -p "$BUILD_DIR/DEBIAN"
mkdir -p "$BUILD_DIR/usr/local/bin"
mkdir -p "$BUILD_DIR/usr/share/newyear-magic"
mkdir -p "$BUILD_DIR/usr/share/applications"

cat << CTRLEOF > "$BUILD_DIR/DEBIAN/control"
Package: $PKG_NAME
Version: $VERSION
Section: utils
Priority: optional
Architecture: all
Depends: python3, python3-gi, gir1.2-gtk-3.0
Maintainer: Sasha <sasha@mint>
Description: Новорічна магія для робочого столу (Версія $VERSION)
 Перетягувана ялинка, власний легкий сніг та ретро-гірлянда поверх усіх вікон та повноекранного відео.
CTRLEOF

cp src/bin/* "$BUILD_DIR/usr/local/bin/"
cp src/share/elka.gif "$BUILD_DIR/usr/share/newyear-magic/"
cp src/applications/newyear-magic.desktop "$BUILD_DIR/usr/share/applications/"

chmod 755 "$BUILD_DIR/DEBIAN"
chmod +x "$BUILD_DIR/usr/local/bin/"*

dpkg-deb --build "$BUILD_DIR" "${PKG_NAME}_${VERSION}_all.deb"
rm -rf "$BUILD_DIR"

echo "✅ Готово! Собран файл: ${PKG_NAME}_${VERSION}_all.deb"
