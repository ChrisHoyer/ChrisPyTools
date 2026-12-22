# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import os
import sys

# include package
sys.path.insert(0, os.path.abspath("../../src"))
import chrispytools

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = "ChrisPyTools"
copyright = f"{chrispytools.CYEAR}, {chrispytools.AUTHOR_NAME} <{chrispytools.AUTHOR_EMAIL}>"

version = chrispytools.__version__

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.todo",
    "sphinx.ext.coverage",
    "sphinx.ext.napoleon",
]

napoleon_google_docstring = True

# show defaults as written in the source, not the values of whole numpy arrays
autodoc_preserve_defaults = True

templates_path = []
exclude_patterns = []

autodoc_default_options = {
    "members": True,
    "noindex": True,
    "special-members": "__repr__",
}

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = "sphinx_rtd_theme"
html_static_path = []
