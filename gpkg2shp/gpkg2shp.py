import argparse
from pathlib import Path
import geopandas as gpd
from tqdm import tqdm

def convertir_geopackages(carpeta_entrada, carpeta_salida, epsg_destino):
    geopackages = list(carpeta_entrada.rglob("*.gpkg"))
    total = len(geopackages)
    exitosos = 0
    sin_crs = 0
    resumen = []

    for ruta in tqdm(geopackages, desc="Convirtiendo"):
        try:
            gdf = gpd.read_file(ruta)
            mensaje_extra = ""

            if gdf.crs is None:
                sin_crs += 1
                if epsg_destino:
                    gdf.set_crs(epsg=epsg_destino, inplace=True)
                    mensaje_extra = f"(CRS indefinido → se asignó EPSG:{epsg_destino})"
                    print(f"⚠️ {ruta.stem}: no tenía CRS → se asignó EPSG:{epsg_destino}")
                else:
                    gdf.set_crs(epsg=4326, inplace=True)
                    mensaje_extra = "(CRS indefinido → se asignó EPSG:4326)"
                    print(f"⚠️ {ruta.stem}: no tenía CRS → se asignó EPSG:4326")
            elif epsg_destino:
                gdf = gdf.to_crs(epsg=epsg_destino)
                mensaje_extra = f"(Reproyectado a EPSG:{epsg_destino})"

            ruta_relativa = ruta.relative_to(carpeta_entrada).with_suffix(".shp")
            ruta_salida = carpeta_salida / ruta_relativa
            ruta_salida.parent.mkdir(parents=True, exist_ok=True)

            gdf.to_file(ruta_salida)
            exitosos += 1
            resumen.append(f"{ruta.stem}: exitoso {mensaje_extra}")

        except Exception as e:
            resumen.append(f"{ruta.stem}: fallido → {e}")

    ruta_resumen = carpeta_salida / "resumen_conversion.txt"
    with ruta_resumen.open("w", encoding="utf-8") as f:
        f.write("RESUMEN DE CONVERSIÓN DE GPKG A SHAPEFILE\n\n")
        f.write(f"Total de capas: {total}\n")
        f.write(f"Capas exitosas: {exitosos}\n")
        f.write(f"Capas fallidas: {total - exitosos}\n")
        f.write(f"Capas sin CRS: {sin_crs}\n\n")
        f.write("Detalle:\n" + "\n".join(resumen))

    print(f"\n📝 Resumen guardado en: {ruta_resumen}")

def main():
    parser = argparse.ArgumentParser(description="Convierte GeoPackages a Shapefile con reproyección opcional.")
    parser.add_argument("--entrada", type=Path, required=True, help="Ruta a la carpeta raíz de GPKG")
    parser.add_argument("--salida", type=Path, required=True, help="Ruta donde se guardarán los shapefiles")
    parser.add_argument("--epsg", type=int, help="EPSG de destino (opcional)")
    args = parser.parse_args()
    convertir_geopackages(args.entrada, args.salida, args.epsg)

if __name__ == "__main__":
    main()
