from setuptools import setup, find_packages

setup(
    name='ismcts-library',  
    version='0.1',  
    description='Una librería para aplicar ISMCTS en la resolución de MRTA+U',  
    long_description=open('README.md').read(),  
    long_description_content_type='text/markdown',  
    author='Lidia García Barragán', 
    author_email='lidiagarciabarragan@gmail.com',  
    url='https://github.com/lidgarbar/ISMCTS-MRTA-U-Library.git', 
    packages=find_packages(),  # Esto encuentra automáticamente todos los paquetes dentro del proyecto
    install_requires=[  # Listamos las dependencias de la librería
        'numpy',  
        'scipy',  
    ],
    python_requires='>=3.6',  # Versión mínima de python
)

