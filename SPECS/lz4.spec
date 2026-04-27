%bcond_with 32bit

Name:           lz4
Version:        1.10.0
Release:        1%{?dist}

Summary:        High-speed data compression library and utilities
Summary(ru):    Высокоскоростная библиотека сжатия данных и утилиты

License:        BSD-2-Clause AND GPL-2.0-or-later
URL:            https://lz4.github.io/lz4

Source0:        https://github.com/lz4/lz4/archive/v%{version}/%{name}-%{version}.tar.gz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

%description
LZ4 is a fast lossless compression library focused on very high compression and
decompression speed. It provides block and streaming compression APIs and is
used widely to accelerate data processing and storage workflows.

%description -l ru
LZ4 — это высокоскоростная библиотека сжатия данных без потерь, ориентированная
на максимальную скорость сжатия и распаковки. Она поддерживает блочное и
потоковое сжатие и широко используется для ускорения обработки и хранения данных.

%package devel
Summary:        Development files for %{name}
Summary(ru):    Файлы разработки для %{name}
Requires:       %{name} = %{version}-%{release}

%description -n %{name}-devel
This package contains development headers, pkg-config files, and symlinks needed
to build applications that use the lz4 library.

%description -l ru -n %{name}-devel
Этот подпакет содержит заголовочные файлы, файлы pkg-config и символьные ссылки,
необходимые для сборки приложений, использующих библиотеку lz4.

%if %{with 32bit}
%package_32bit
%endif

%prep
%autosetup -p1

%build
mkdir -pv build64
mkdir -pv build32
find . -mindepth 1 -maxdepth 1 ! -name build64 -exec cp -rv {} build64/ \;
find . -mindepth 1 -maxdepth 1 ! -name build32 -exec cp -rv {} build32/ \;

pushd build64
%make BUILD_STATIC=no PREFIX=/usr
popd

%if %{with 32bit}
pushd build32
CC="gcc -m32" make BUILD_STATIC=no
popd
%endif

%install
pushd build64
%make_install PREFIX="%{_usr}" %{?_smp_mflags}
find %{buildroot}/usr/lib -type f -name "*.so.*" -print -exec chmod -v 755 {} +
sleep 1
for lib in $(find %{buildroot}/usr/lib -type f -name "*.so.*"); do
  if file "$lib" | grep -q "ELF 32-bit"; then
    echo "ERROR: !!!Found a 32-bit library in /usr/lib: $lib" >&2
    file "$lib" >&2
    exit 1
  fi
done
popd

%if %{with 32bit}
pushd build32
mkdir -pv %{buildroot}/usr/lib32/
make BUILD_STATIC=no PREFIX=/usr LIBDIR=/usr/lib32 DESTDIR=$(pwd)/m32 install &&
cp -a m32/usr/lib32/* %{buildroot}/usr/lib32/
find %{buildroot}/usr/lib32 -type f -name "*.so.*" -print -exec chmod -v 755 {} +
sleep 1
for lib in $(find %{buildroot}/usr/lib32 -type f -name "*.so.*"); do
  if file "$lib" | grep -q "ELF 64-bit"; then
    echo "ERROR: !!!Found a 64-bit library in /usr/lib32: $lib" >&2
    file "$lib" >&2
    exit 1
  fi
done
popd
%endif

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%defattr(-,root,root)
%{_bindir}/*
%{_libdir}/liblz4.so.*
%{_datadir}/*
%{_mandir}/man1/*

%files devel
%defattr(-,root,root)
%{_libdir}/liblz4.so
%{_libdir}/*.a
%{_libdir}/pkgconfig/*
%{_includedir}/*

%if %{with 32bit}
%files_32bit
%endif

%changelog
* Tue Jan 07 2025 NiceOS Team <niceos@ncsgp.ru> - 1.10.0-1
- Initial build for NICE OS
  Первая сборка для НАЙС.ОС
