# ---------------------------------------------------------------------------
#   Puede cambiar cualquier argumento desde la línea de comandos. e.g., 
#   make CXX=g++ TARGET=my_solver
# ---------------------------------------------------------------------------

SRC    := main.cpp
LIBSRC := ode12.cpp
HDR    := ode12.hpp
TARGET := ode12_solver

CXX ?= c++

# --- Detección SO ----------------------------------------------------
UNAME_S := $(shell uname -s)
UNAME_M := $(shell uname -m)

ifeq ($(UNAME_S),)
	# No uname 
	PLATFORM := win_cmd
else ifneq ($(strip $(findstring MINGW,$(UNAME_S))$(findstring MSYS,$(UNAME_S))$(findstring CYGWIN,$(UNAME_S))),)
	# Windows con POSIX (MSYS2 / MinGW / Cygwin)
	PLATFORM := win_sh
else
	PLATFORM := unix
endif

# --- Arquitectura (x86_64 vs arm64; fallback a Windows) ---------
ifeq ($(UNAME_M),)
	ifeq ($(PROCESSOR_ARCHITEW6432),ARM64)
		ARCH := arm64
	else ifeq ($(PROCESSOR_ARCHITECTURE),ARM64)
		ARCH := arm64
	else
		ARCH := x86_64
	endif
else
	ARCH := $(UNAME_M)
endif

ifneq ($(filter x86_64 amd64 AMD64 i686 i386,$(ARCH)),)
	CPU_FLAG := -march=native
else ifneq ($(filter arm64 aarch64 ARM64,$(ARCH)),)
	CPU_FLAG := -mcpu=native
else
    # Desconocido: Dejar que el compilador elija
	CPU_FLAG :=
endif

# --- Comandos para cada plataforma ----------------------------------------
ifeq ($(PLATFORM),win_cmd)
	EXEEXT    := .exe
	RUN       := $(TARGET)$(EXEEXT)
	RUN_DBG   := $(TARGET)_debug$(EXEEXT)
	RM        := del /q
	DEBUG_SAN :=
else ifeq ($(PLATFORM),win_sh)
	EXEEXT    := .exe
	RUN       := ./$(TARGET)$(EXEEXT)
	RUN_DBG   := ./$(TARGET)_debug$(EXEEXT)
	RM        := rm -f
	DEBUG_SAN :=
else
	EXEEXT    :=
	RUN       := ./$(TARGET)
	RUN_DBG   := ./$(TARGET)_debug
	RM        := rm -f
	DEBUG_SAN := -fsanitize=address,undefined
endif

TARGET_BIN := $(TARGET)$(EXEEXT)
TARGET_DBG := $(TARGET)_debug$(EXEEXT)

CXXFLAGS    := -std=c++20 -O3 $(CPU_FLAG) -ffast-math -fno-math-errno -flto -Wall -Wextra
LIBFLAGS    := -std=c++20 -O3 $(CPU_FLAG) -ffast-math -fno-math-errno -fno-lto -Wall -Wextra
DEBUG_FLAGS := -std=c++20 -O0 -g -Wall -Wextra $(DEBUG_SAN)

.PHONY: all run debug clean help

all: $(TARGET_BIN)

# Precompilación .hpp. Se actualiza si se cambia .hpp o .cpp.
ode12.o: $(LIBSRC) $(HDR)
	@echo "Precompilando ($(LIBSRC))..."
	$(CXX) $(LIBFLAGS) -c $(LIBSRC) -o $@

# Recopilación tras cambios
main.o: $(SRC) $(HDR)
	@echo "Compilando $(SRC)..."
	$(CXX) $(CXXFLAGS) -c $(SRC) -o $@

$(TARGET_BIN): main.o ode12.o
	@echo "Linking $(TARGET_BIN)..."
	$(CXX) $(CXXFLAGS) main.o ode12.o -o $@
	@echo "Fin. Ejecute mediante '$(RUN)' o 'make run'."

run: $(TARGET_BIN)
	@echo "Ejecutando $(TARGET_BIN)..."
	@$(RUN)

debug: $(SRC) $(LIBSRC) $(HDR)
	@echo "Ejecutando en modo debug..."
	$(CXX) $(DEBUG_FLAGS) $(SRC) $(LIBSRC) -o $(TARGET_DBG)
	@echo "Ejecutando $(TARGET_DBG)..."
	@$(RUN_DBG)

clean:
	@echo "Limpieza de archivos compilados..."
	@$(RM) $(TARGET_BIN) $(TARGET_DBG) *.o
	@echo "Fin de limpieza."

help:
	@echo "Comandos disponislbes: make | make run | make debug | make clean"