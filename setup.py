#!/usr/bin/env python

from setuptools import find_packages, setup

with open('README.md') as f:
    long_description = f.read()

setup(name="pipelinewise-target-snowflake",
      version="2.3.0",
      description="Singer.io target for loading data to Snowflake - PipelineWise compatible",
      long_description=long_description,
      long_description_content_type='text/markdown',
      author="Wise",
      url='https://github.com/transferwise/pipelinewise-target-snowflake',
      classifiers=[
          'License :: OSI Approved :: Apache Software License',
          'Programming Language :: Python :: 3 :: Only',
          'Programming Language :: Python :: 3.13',
      ],
      py_modules=["target_snowflake"],
      python_requires='>=3.13,<3.14',
      install_requires=[
          'pipelinewise-singer-python==1.*',
          'snowflake-connector-python>=4.8.1,<5',
          'inflection==0.5.1',
          'joblib>=1.2',
          'boto3>=1.28.20',
          'jsonschema>=3.2,<4',
          'python-dateutil>=2.8.2,<3',
          'pandas>=2.3.3,<3',
          'pyarrow>=26,<27',
          'cryptography>=3.4.8',
      ],
      extras_require={
          "test": [
              "pylint>=3,<5",
              'pytest>=8,<10',
              'pytest-cov>=5,<8',
              "python-dotenv>=1.2,<2"
          ]
      },
      entry_points="""
          [console_scripts]
          target-snowflake=target_snowflake:main
      """,
      packages=find_packages(exclude=['tests*']),
      )
