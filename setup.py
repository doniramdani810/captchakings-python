from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="captchakings",
    version="1.0.0",
    author="CaptchaKings",
    author_email="support@captchakings.com",
    description="AI-powered CAPTCHA solver SDK. Solve reCAPTCHA, hCaptcha, Turnstile, and 40+ types.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/CaptchaKings/captchakings-python",
    project_urls={
        "Documentation": "https://captchakings.com/docs",
        "Bug Tracker": "https://github.com/CaptchaKings/captchakings-python/issues",
        "Homepage": "https://captchakings.com",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Internet :: WWW/HTTP",
    ],
    python_requires=">=3.7",
    install_requires=[
        "requests>=2.25.0",
    ],
    keywords=[
        "captcha", "solver", "recaptcha", "hcaptcha", "turnstile",
        "funcaptcha", "geetest", "amazon-waf", "datadome", "ocr",
        "captcha-solver", "anti-captcha", "2captcha", "capsolver",
        "automation", "web-scraping", "captchakings"
    ],
)
