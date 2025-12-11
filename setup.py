from setuptools import setup, find_packages

setup(
    name="weather-cli",
    version="1.0",
    packages=find_packages(),  
    install_requires=[
        "typer",
        "requests",
        "yaspin",
        "python-dotenv",
        "inquirer",
    ],
    extras_require={
        "test": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "pytest-mock>=3.10.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "weather=weather_cli.main:app",
            "weather-config=weather_cli.config:setup"
        ],
    },
)