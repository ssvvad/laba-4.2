from __future__ import annotations

from pathlib import Path

from setuptools import Extension, setup

import pybind11


ROOT = Path(__file__).parent.resolve()

ext_modules = [
    Extension(
        name="sll_dyn",
        sources=[str(ROOT / "cpp" / "sll_dyn.cpp")],
        include_dirs=[pybind11.get_include()],
        language="c++",
        extra_compile_args=["/std:c++17"] if (Path().anchor != "/") else ["-std=c++17"],
    ),
    Extension(
        name="sll_stl",
        sources=[str(ROOT / "cpp" / "sll_stl.cpp")],
        include_dirs=[pybind11.get_include()],
        language="c++",
        extra_compile_args=["/std:c++17"] if (Path().anchor != "/") else ["-std=c++17"],
    ),
]


setup(
    name="laba_4_2_sll_gui",
    version="0.1.0",
    description="GUI for singly linked list with C++ backends",
    ext_modules=ext_modules,
    zip_safe=False,
)

