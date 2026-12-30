"""Generated headers must compile cleanly on every C/C++ compiler available.

String checks prove shape; only a compiler proves the output is valid. This is a
data-driven matrix built from the shared toolchain registry
(``tools/toolchains.py``) -- each compiler found on PATH is exercised across the
standards it supports, and absent compilers are *skipped*, never failed, so the
suite stays green whether a machine has one toolchain or five.

GNU-family compilers are held to ``-Werror`` (output must be warning-free); MSVC
is checked for compilability only (its MMIO-header warnings are noisy and
unverified). armcc / IAR are licensed and skip unless installed; their command
shapes are best-effort. See the README "Compiler support" section.
"""

from __future__ import annotations

import os
import subprocess

import pytest

from tools.toolchains import SOURCE_EXTENSION, cases, compile_command, resolve

_CASES = cases()
_IDS = [f"{language}-{toolchain.key}-{std}" for language, toolchain, std in _CASES]

# main() bodies exercising each header's symbols. C89 requires declarations
# before statements, so every declaration comes first.
_MINIMAL_MAIN = (
    "int main(void) {\n"
    "    volatile uint32_t v = DC_GPIOA_MODER;\n"
    "    dc_irqn_e irq = DC_TIM1_UP_IRQ;\n"
    "    volatile uint32_t cc = DC_PWMA->CC[3].CC;\n"
    "    volatile uint32_t cci = DC_PWMA_CCI(1);\n"
    "    volatile uint32_t ccmr = DC_TIM1_CCMR1_INPUT;\n"
    "    volatile uint32_t xfer = DC_DMA_CH_XFER_PERIPH(DC_DMA_CH_RX);\n"
    "    volatile uint8_t crc8 = DC_CRC_DR8;\n"
    "    volatile uint32_t ccv = DC_PWMA_CC(2);\n"
    "    volatile uint32_t ch = DC_DMA->CH[1].CTRL;\n"
    "    volatile uint32_t chi = DC_DMA_CH_CTRL(DC_DMA_CH_TX);\n"
    "    volatile uint32_t od = DC_GPIOA_ODR_OD_Msk(15);\n"
    "    (void)v; (void)irq; (void)cc; (void)cci; (void)ccv; (void)ch; (void)chi; (void)od;\n"
    "    (void)ccmr; (void)xfer; (void)crc8;\n"
    "    dc_nvic_enable(DC_UART0_IRQ);\n"
    "    dc_nvic_set_priority(DC_TIM1_UP_IRQ, 2);\n"
    "    (void)dc_nvic_get_pending(DC_UART0_IRQ);\n"
    "    return (int)dc_irq_prio(1);\n"
    "}\n"
)
# The flawed lint-demo device: touch a plain register and the out-of-block one
# (LD_FLASH_FAR) so the header's static-asserts -- including the floor-asserted
# sizeof -- are compiled on every toolchain.
_LINT_DEMO_MAIN = (
    "int main(void) {\n"
    "    volatile uint32_t a = LD_UART_DR;\n"
    "    volatile uint32_t b = LD_FLASH_FAR;\n"
    "    volatile uint32_t c = LD_DMAX_CH_CTRL(1);\n"
    "    volatile uint32_t d = LD_TMRX1_CR;\n"
    "    volatile uint32_t e = LD_ALTX_A_IN;\n"
    "    (void)a; (void)b; (void)c; (void)d; (void)e;\n"
    "    return 0;\n"
    "}\n"
)


def _assert_header_compiles(language, toolchain, std, tmp_path, header_path, main_body):
    exe = resolve(toolchain.executables)
    if exe is None:
        pytest.skip(f"{toolchain.key} not on PATH")
    if toolchain.style == "msvc" and not os.environ.get("INCLUDE"):
        pytest.skip("cl found but no MSVC environment (INCLUDE unset)")

    source = tmp_path / f"main.{SOURCE_EXTENSION[language]}"
    source.write_text(f'#include "{header_path.as_posix()}"\n{main_body}', encoding="utf-8")
    output = tmp_path / ("out.obj" if toolchain.style == "msvc" else "out.o")
    result = subprocess.run(
        compile_command(toolchain, exe, std, str(source), str(output)),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"{toolchain.key} {std}:\n{result.stdout}\n{result.stderr}"


@pytest.mark.parametrize("language,toolchain,std", _CASES, ids=_IDS)
def test_golden_header_compiles(language, toolchain, std, tmp_path, golden_header_path):
    _assert_header_compiles(language, toolchain, std, tmp_path, golden_header_path, _MINIMAL_MAIN)


@pytest.mark.parametrize("language,toolchain,std", _CASES, ids=_IDS)
def test_lint_demo_header_compiles(language, toolchain, std, tmp_path, lint_demo_golden_path):
    # A flawed footprint is a linter finding, not a codegen failure -- the header
    # must still compile cleanly on every toolchain the golden does.
    _assert_header_compiles(
        language, toolchain, std, tmp_path, lint_demo_golden_path, _LINT_DEMO_MAIN
    )


def _gnu_c_compiler() -> str | None:
    return resolve(("gcc", "cc", "clang"))


@pytest.mark.skipif(_gnu_c_compiler() is None, reason="no GNU C compiler on PATH")
def test_unused_helper_is_warning_free_on_c89(tmp_path, golden_header_path):
    # On C89 the priority helper degrades to `static __attribute__((unused))`; a
    # TU that includes the header but never calls it must stay warning-free under
    # -Wall -Werror -- the REGFORGE_INLINE unused attribute is what guarantees it.
    exe = _gnu_c_compiler()
    source = tmp_path / "unused.c"
    source.write_text(
        f'#include "{golden_header_path.as_posix()}"\nint main(void) {{ return 0; }}\n',
        encoding="utf-8",
    )
    result = subprocess.run(
        [
            exe,
            "-std=c89",
            "-pedantic-errors",
            "-Wall",
            "-Werror",
            "-c",
            str(source),
            "-o",
            str(tmp_path / "out.o"),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
