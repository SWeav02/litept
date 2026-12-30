Name:           litept
Version:        %{pkg_version}
Release:        1%{?dist}
Summary:        Lightweight Periodic Table Elemental & Solid-State Heatmap GUI

License:        MIT
URL:            https://github.com/SWeav02/litept
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
Requires:       python3 >= 3.10
Requires:       python3-gobject
Requires:       gtk3
Requires:       webkit2gtk4.1

%description
Visualize heatmaps and proportional-ball charts of 70+ elemental, structural,
and solid-state properties across all 118 elements, including crystal-system
grouped space groups, side-by-side comparison tables, session persistence,
built-in scientific citations, live OS light/dark theme sync, and CSV export.
Uses the OS-maintained WebKitGTK WebView with an embedded 36 KB dataset.

%prep
%setup -q

%build
# Pure Python + embedded dataset + static WebView UI; no compilation required.

%install
mkdir -p %{buildroot}/usr/bin
mkdir -p %{buildroot}/usr/share/litept
mkdir -p %{buildroot}/usr/share/applications
mkdir -p %{buildroot}/usr/share/icons/hicolor/scalable/apps
mkdir -p %{buildroot}/usr/share/icons/hicolor/256x256/apps

cp -a src/litept %{buildroot}/usr/share/litept/litept
python3 scripts/build_web.py --compact-dir %{buildroot}/usr/share/litept/litept/web

cat > %{buildroot}/usr/bin/litept << 'EOF'
#!/usr/bin/env bash
export PYTHONPATH="/usr/share/litept${PYTHONPATH:+:$PYTHONPATH}"
exec /usr/bin/python3 -m litept "$@"
EOF
chmod 0755 %{buildroot}/usr/bin/litept

install -m 0644 assets/logo.svg %{buildroot}/usr/share/icons/hicolor/scalable/apps/litept.svg
install -m 0644 assets/litept.png %{buildroot}/usr/share/icons/hicolor/256x256/apps/litept.png
install -m 0644 packaging/linux/litept.desktop %{buildroot}/usr/share/applications/litept.desktop

%post
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -f -t /usr/share/icons/hicolor || true
fi
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications || true
fi

%postun
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -f -t /usr/share/icons/hicolor || true
fi
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications || true
fi

%files
%license LICENSE
%doc README.md
/usr/bin/litept
/usr/share/litept/
/usr/share/applications/litept.desktop
/usr/share/icons/hicolor/scalable/apps/litept.svg
/usr/share/icons/hicolor/256x256/apps/litept.png
