# ============================================================================ #
# Author and Copyright © 2021-2024 Harald Hanöfner
# MIT License
# ============================================================================ #

"""
Contains metadata of the package/project.

Do not import non-native dependencies here. This module is also imported when
building the distributions, and it will probably fail, since dependencies are
very likely not installed.

Also pay attention to have this metadata not in contradiction to the information
within ``pyproject.toml``.
"""

VERSION = "1.1"
PKG_INFO = dict(
    name="sampleproject",
    title="Sample project",
    description="Summary",
    version=VERSION,
    date="Unreleased",
    author="Harald Hanöfner",
    author_email="",
    copyright="Copyright © 2000-2024 Harald Hanöfner",
    license="MIT License",
    project_urls={},
    brand="HCodeXX",
    keywords="",
    python_requires=">=3.9",
    classifiers=[],
)
