"""
Setup script for Processing Lambda
"""
from setuptools import setup, find_packages

setup(
    name='processing-lambda',
    version='1.0.0',
    packages=find_packages(),
    install_requires=[
        'boto3==1.34.34',
        'PyPDF2==3.0.1',
    ],
    extras_require={
        'dev': [
            'pytest==8.0.0',
            'hypothesis==6.98.3',
            'moto==5.0.0',  # For mocking AWS services
        ]
    }
)
