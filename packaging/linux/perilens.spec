Name:           perilens
Version:        %{pkg_version}
Release:        1%{?dist}
Summary:        Lightweight Periodic Table Elemental & Solid-State Heatmap GUI

License:        MIT
URL:            https://github.com/SWeav02/perilens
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
mkdir -p %{buildroot}/usr/share/perilens
mkdir -p %{buildroot}/usr/share/applications
mkdir -p %{buildroot}/usr/share/icons/hicolor/scalable/apps
mkdir -p %{buildroot}/usr/share/icons/hicolor/256x256/apps

cp -a src/perilens %{buildroot}/usr/share/perilens/perilens
python3 scripts/build_web.py --compact-dir %{buildroot}/usr/share/perilens/perilens/web

cat > %{buildroot}/usr/bin/perilens << 'EOF'
#!/usr/bin/env bash
export PYTHONPATH="/usr/share/perilens${PYTHONPATH:+:$PYTHONPATH}"
exec /usr/bin/python3 -m perilens "$@"
EOF
chmod 0755 %{buildroot}/usr/bin/perilens

install -m 0644 assets/logo.svg %{buildroot}/usr/share/icons/hicolor/scalable/apps/perilens.svg
install -m 0644 assets/perilens.png %{buildroot}/usr/share/icons/hicolor/256x256/apps/perilens.png
install -m 0644 packaging/linux/perilens.desktop %{buildroot}/usr/share/applications/perilens.desktop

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
/usr/bin/perilens
/usr/share/perilens/
/usr/share/applications/perilens.desktop
/usr/share/icons/hicolor/scalable/apps/perilens.svg
/usr/share/icons/hicolor/256x256/apps/perilens.png
