from setuptools import setup, find_packages

setup(
    name='mrta_u_library',
    version='0.1',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
)