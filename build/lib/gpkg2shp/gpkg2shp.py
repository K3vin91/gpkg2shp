import argparse
from pathlib import Path
import geopandas as gpd
from tqdm import tqdm
from pyproj import CRS
import fiona

def convertir_geopackages(carpeta_entrada, carpeta_salida, epsg_destino=None):
    geopackages = list(carpeta_entrada.rglob("*.gpkg"))
    total = len(geopackages)
    exitosos = 0
    sin_crs = 0
    capas_sin_crs = []
    resumen = []

    for ruta in tqdm(geopackages, desc="🔄 Convirtiendo GPKG"):
        try:
            # Obtener la lista de capas dentro del GPKG
            capas = fiona.listlayers(ruta)
            for capa_nombre in capas:
                gdf = gpd.read_file(ruta, layer=capa_nombre)
                mensaje_extra = ""

                if gdf.crs is None:
                    sin_crs += 1
                    capas_sin_crs.append(f"{ruta.stem}:{capa_nombre}")
                    if epsg_destino:
                        gdf.set_crs(epsg=epsg_destino, inplace=True)
                        mensaje_extra = f"(CRS indefinido → se asignó EPSG:{epsg_destino})"
                        print(f"⚠️ {ruta.stem}:{capa_nombre} → se asignó EPSG:{epsg_destino}")
                    else:
                        gdf.set_crs(epsg=4326, inplace=True)
                        mensaje_extra = "(CRS indefinido → se asignó EPSG:4326)"
                        print(f"⚠️ {ruta.stem}:{capa_nombre} → se asignó EPSG:4326")
                elif epsg_destino:
                    gdf = gdf.to_crs(epsg=epsg_destino)
                    mensaje_extra = f"(Reproyectado a EPSG:{epsg_destino})"
                    print(f"✅ {ruta.stem}:{capa_nombre} → reproyectado a EPSG:{epsg_destino}")
                else:
                    print(f"✅ {ruta.stem}:{capa_nombre} → CRS conservado ({gdf.crs.to_string()})")

                # Guardar cada capa como shapefile
                ruta_relativa = ruta.relative_to(carpeta_entrada) / capa_nombre
                ruta_salida = carpeta_salida / ruta_relativa.with_suffix(".shp")
                ruta_salida.parent.mkdir(parents=True, exist_ok=True)

                gdf.to_file(ruta_salida)
                exitosos += 1
                resumen.append(f"{ruta.stem}:{capa_nombre} → exitoso {mensaje_extra}")

        except Exception as e:
            print(f"❌ {ruta.stem}: fallido → {e}")
            resumen.append(f"{ruta.stem}: fallido → {e}")

    # Guardar resumen
    ruta_resumen = carpeta_salida / "resumen_conversion.txt"
    with ruta_resumen.open("w", encoding="utf-8") as f:
        f.write("RESUMEN DE CONVERSIÓN DE GPKG A SHAPEFILE\n\n")
        f.write(f"Total de GPKG: {total}\n")
        f.write(f"Capas exitosas: {exitosos}\n")
        f.write(f"Capas fallidas: {total - exitosos}\n")
        f.write(f"Capas sin CRS: {sin_crs}\n\n")
        if capas_sin_crs:
            f.write("Lista de capas sin CRS:\n")
            f.write("\n".join(capas_sin_crs) + "\n\n")
        f.write("Detalle:\n" + "\n".join(resumen))

    print(f"\n📝 Resumen guardado en: {ruta_resumen}")

def main():
    parser = argparse.ArgumentParser(description="Convierte todas las capas de GeoPackages a Shapefile con reproyección opcional.")
    parser.add_argument("--entrada", type=Path, required=True, help="Ruta a la carpeta raíz de GPKG")
    parser.add_argument("--salida", type=Path, required=True, help="Ruta donde se guardarán los shapefiles")
    parser.add_argument("--epsg", type=int, help="EPSG de destino (opcional)")
    args = parser.parse_args()

    # Validar EPSG si se proporcionó
    if args.epsg is not None:
        try:
            CRS.from_user_input(args.epsg)
        except Exception:
            parser.error(f"⚠️ EPSG inválido: {args.epsg}. Introduce un número EPSG válido existente.")

    convertir_geopackages(args.entrada, args.salida, args.epsg)

if __name__ == "__main__":
    main()
