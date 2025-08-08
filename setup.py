from setuptools import setup, find_packages

setup(
    name="gpkg2shp",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "geopandas",
        "tqdm"
    ],
    entry_points={
        'console_scripts': [
            'gpkg2shp=gpkg2shp.gpkg2shp:main',
        ],
    },
    author="Kevin Irias",
    description="Convierte archivos GeoPackage a Shapefile con reproyección opcional y resumen de resultados.",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.7',
)
