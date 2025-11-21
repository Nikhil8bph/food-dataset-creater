from setuptools import setup, find_packages

setup(
    name="food-nutrition-scraper",
    version="1.0.0",
    description="A Python application for scraping food nutrition data using Ollama and Crawl4AI",
    author="Food Scraper Team",
    packages=find_packages(),
    install_requires=[
        "langchain-ollama>=1.0.0",
        "crawl4ai>=0.7.7",
        "playwright>=1.49.0",
        "pydantic>=2.10.0",
        "nest_asyncio>=1.5.0",
        "python-dotenv>=1.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
        ]
    },
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "food-scraper=main:run_scraper",
        ],
    },
)