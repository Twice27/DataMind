"""Setup script for DataMind."""

from setuptools import setup, find_packages
from pathlib import Path

here = Path(__file__).parent
long_description = (here / "README.md").read_text(encoding="utf-8")

setup(
    name="datamind",
    version="0.1.0",
    author="Twice27",
    description="AI-Powered Data Enrichment Engine — ETL pipeline with DeepSeek and MiMo models",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Twice27/DataMind",
    project_urls={
        "Bug Tracker": "https://github.com/Twice27/DataMind/issues",
        "Source": "https://github.com/Twice27/DataMind",
    },
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "pandas>=1.5.0",
        "requests>=2.28.0",
    ],
    extras_require={
        "openai": ["openai>=1.0.0"],
        "dev": ["pytest>=7.0", "black", "ruff"],
    },
    entry_points={
        "console_scripts": [
            "datamind=datamind.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
)
