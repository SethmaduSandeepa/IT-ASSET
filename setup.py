#!/usr/bin/env python3
"""
Setup script for IT Asset Management Application
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="IT-Asset-Manager",
    version="1.0.0",
    author="Your Organization",
    description="IT Asset Management System with Barcode Generation and Printing",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/it-asset-manager",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.13",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.10",
    install_requires=[
        "pillow>=9.0.0",
        "python-barcode[images]>=1.13.0",
        "pandas>=1.3.0",
        "openpyxl>=3.6.0",
        "pyusb>=1.2.0",
    ],
    entry_points={
        "console_scripts": [
            "asset-manager=app:main",
        ],
    },
)
