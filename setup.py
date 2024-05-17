# ============================================================================ #
# Author and Copyright © 2004-2024 Harald Hanöfner
# MIT License
# ============================================================================ #

"""
The setup module for this project.

See:
https://packaging.python.org/en/latest/distributing.html
https://setuptools.readthedocs.io/en/latest/setuptools.html
https://github.com/pypa/sampleproject
"""

from pathlib import Path

from setuptools import find_namespace_packages, setup

HERE = Path(__file__).resolve().parent

# Extract package metadata.
with open(HERE / "src/sampleproject/__metadata__.py", encoding="utf-8") as fp:
    exec(fp.read())
    PKG_INFO = locals().get("PKG_INFO")

# ============================================================================ #

# Build setup
setup(
    name=PKG_INFO["name"],
    version=PKG_INFO["version"],
    description=PKG_INFO["description"],
    author=PKG_INFO["author"],
    author_email=PKG_INFO["author_email"],
    license=PKG_INFO["license"],
    classifiers=PKG_INFO["classifiers"],
    keywords=PKG_INFO["keywords"],
    project_urls=PKG_INFO["project_urls"],
    packages=find_namespace_packages(where="src"),
    package_dir={"": "src"},
    install_requires=["pywin32;platform_system=='Windows'"],
    extras_require={"GUI-library": ["wxPython"]},
    python_requires=PKG_INFO["python_requires"],
    include_package_data=True,
    package_data={},
    data_files=[],
    scripts=[],
    entry_points={},
    zip_safe=False,
)
