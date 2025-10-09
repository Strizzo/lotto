from setuptools import setup, find_packages

setup(
    name="italian-lotto",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "pandas>=1.3.0",
        "numpy>=1.20.0",
        "scipy>=1.7.0",
    ],
    author="Your Name",
    author_email="your.email@example.com",
    description="Italian Lotto betting strategy analysis",
    keywords="lottery, italian lotto, betting, statistics",
    python_requires=">=3.8",
)