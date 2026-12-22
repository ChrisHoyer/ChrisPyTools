from pathlib import Path

from setuptools import find_packages, setup

AUTHOR_NAME = "Chris Hoyer"
AUTHOR_EMAIL = "info@chrishoyer.de"

ROOT = Path(__file__).resolve().parent


# get latest version from source code
def get_version():
    v = {}
    for line in (ROOT / "src" / "chrispytools" / "__init__.py").read_text().splitlines():
        if line.strip().startswith("__version__"):
            exec(line, v)  # noqa: S102
            return v["__version__"]
    raise OSError("__version__ string not found")


# get description from readme.md
def get_description():
    return (ROOT / "README.md").read_text(encoding="utf-8")


setup(
    name="chrispytools",
    version=get_version(),
    description="Tools for plotting, signal processing and control theory to quickly analyze measurement and simulation data.",
    url="https://github.com/ChrisHoyer/ChrisPyTools.git",
    author=AUTHOR_NAME,
    author_email=AUTHOR_EMAIL,
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    install_requires=["numpy>=1.21", "matplotlib>=3.6", "scipy>=1.7", "sympy>=1.12"],
    extras_require={"rf": ["scikit-rf>=1.9"]},
    long_description=get_description(),
    long_description_content_type="text/markdown",
)
