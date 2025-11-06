from setuptools import setup, find_packages

setup(
    name="mrta_u_library",
    version="0.1.0",
    author="Lidia García",
    author_email="lidiagarciabarragan@gmail.com",
    description="A library for Multi-Robot Task Allocation with Uncertainty (MRTA+U), including IS-MCTS, Greedy, and Random algorithms.",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/lidgarbar/ISMCTS-MRTA-U-Library.git",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Programming Language :: Python :: 3.10",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.10",
    install_requires=[
        "pandas>=2.0.0",
        "openpyxl>=3.1.0"
    ],
    entry_points={
        "console_scripts": [
            "mrta-u=mrta_u_library.main:main"
        ]
    },
)
