from pymongo import MongoClient
from pymongo.errors import PyMongoError, ConnectionFailure
from bson.objectid import ObjectId


# Configuracion de MongoDB
URL = "mongodb://localhost:27017/"
BASE_DATOS = "biblioteca"

cliente = MongoClient(URL, serverSelectionTimeoutMS=5000)
bd = cliente[BASE_DATOS]
coleccion = bd["libros"]


# Clase principal
class Biblioteca:

    def __init__(self):
        pass

    def agregar_libro(self, titulo, autor, genero, estado):

        try:
            libro = {
                "titulo": titulo,
                "autor": autor,
                "genero": genero,
                "estado": estado
            }

            coleccion.insert_one(libro)

            print("\nLibro agregado correctamente.")

        except PyMongoError as e:
            print("Error al agregar el libro:", e)

    def listar_libros(self):

        print("\nLista de libros\n")

        try:
            libros = coleccion.find()

            encontrado = False

            for libro in libros:
                encontrado = True

                print("ID:", libro["_id"])
                print("Título:", libro["titulo"])
                print("Autor:", libro["autor"])
                print("Género:", libro["genero"])
                print("Estado:", libro["estado"])
                print("---------------------------------------")

            if not encontrado:
                print("No hay libros registrados.")

        except (PyMongoError, KeyError) as e:
            print("Error al listar los libros:", e)

    def buscar_libros(self, termino):

        print("\nResultados\n")

        try:
            libros = coleccion.find({
                "$or": [
                    {"titulo": {"$regex": termino, "$options": "i"}},
                    {"autor": {"$regex": termino, "$options": "i"}},
                    {"genero": {"$regex": termino, "$options": "i"}}
                ]
            })

            encontrado = False

            for libro in libros:
                encontrado = True

                print("ID:", libro["_id"])
                print("Título:", libro["titulo"])
                print("Autor:", libro["autor"])
                print("Género:", libro["genero"])
                print("Estado:", libro["estado"])
                print("---------------------------------------")

            if not encontrado:
                print("No se encontraron libros.")

        except (PyMongoError, KeyError) as e:
            print("Error al buscar libros:", e)

    def obtener_libro(self, id_libro):

        try:
            if not ObjectId.is_valid(id_libro):
                return None

            libro = coleccion.find_one({
                "_id": ObjectId(id_libro)
            })

            if libro is None:
                return None

            return (
                str(libro["_id"]),
                libro["titulo"],
                libro["autor"],
                libro["genero"],
                libro["estado"]
            )

        except (PyMongoError, KeyError) as e:
            print("Error al obtener el libro:", e)
            return None

    def actualizar_libro(self, id_libro, titulo, autor, genero, estado):

        try:
            if not ObjectId.is_valid(id_libro):
                print("ID de libro inválido.")
                return

            resultado = coleccion.update_one(
                {"_id": ObjectId(id_libro)},
                {
                    "$set": {
                        "titulo": titulo,
                        "autor": autor,
                        "genero": genero,
                        "estado": estado
                    }
                }
            )

            if resultado.matched_count == 0:
                print("No existe un libro con ese ID.")
                return

            print("Libro actualizado correctamente.")

        except PyMongoError as e:
            print("Error al actualizar el libro:", e)

    def eliminar_libro(self, id_libro):

        try:
            if not ObjectId.is_valid(id_libro):
                print("ID de libro inválido.")
                return

            resultado = coleccion.delete_one({
                "_id": ObjectId(id_libro)
            })

            if resultado.deleted_count == 0:
                print("No existe un libro con ese ID.")
                return

            print("Libro eliminado correctamente.")

        except PyMongoError as e:
            print("Error al eliminar el libro:", e)

    def cerrar(self):
        cliente.close()


def mostrar_menu():

    print("\nBiblioteca")
    print("1. Agregar nuevo libro")
    print("2. Actualizar información de un libro")
    print("3. Eliminar libro")
    print("4. Ver listado de libros")
    print("5. Buscar libros")
    print("6. Salir")


def agregar_libro(biblioteca):

    print("\nDatos del libro que desea agregar")

    titulo = input("Título: ").strip()
    autor = input("Autor: ").strip()
    genero = input("Género: ").strip()

    print("\nEstado de lectura:")
    print("1. Leído")
    print("2. No leído")

    opcion = input("Seleccione una opción: ").strip()

    if opcion == "1":
        estado = "leído"

    elif opcion == "2":
        estado = "no leído"

    else:
        print("Opción de estado inválida.")
        return

    if titulo == "" or autor == "" or genero == "":
        print("Todos los campos son obligatorios.")
        return

    biblioteca.agregar_libro(titulo, autor, genero, estado)


def actualizar_libro(biblioteca):

    print("\nActualizar libro")

    id_libro = input("ID del libro: ").strip()

    libro = biblioteca.obtener_libro(id_libro)

    if libro is None:
        print("No existe ese libro o el ID es inválido.")
        return

    print("\nDatos actuales:")
    print("Título:", libro[1])
    print("Autor:", libro[2])
    print("Género:", libro[3])
    print("Estado:", libro[4])

    print("\nPresione ENTER para mantener el dato actual.")

    titulo = input("Nuevo título: ").strip()
    autor = input("Nuevo autor: ").strip()
    genero = input("Nuevo género: ").strip()

    print("\nEstado:")
    print("1. Leído")
    print("2. No leído")

    opcion = input("Nuevo estado: ").strip()

    if titulo == "":
        titulo = libro[1]

    if autor == "":
        autor = libro[2]

    if genero == "":
        genero = libro[3]

    if opcion == "1":
        estado = "leído"

    elif opcion == "2":
        estado = "no leído"

    elif opcion == "":
        estado = libro[4]

    else:
        print("Opción de estado inválida.")
        return

    biblioteca.actualizar_libro(
        id_libro, titulo, autor, genero, estado
    )


def eliminar_libro(biblioteca):

    print("\nEliminar libro")

    id_libro = input("ID del libro: ").strip()

    libro = biblioteca.obtener_libro(id_libro)

    if libro is None:
        print("No existe un libro con ese ID.")
        return

    print("\nLibro seleccionado:", libro[1])

    confirmacion = input(
        "¿Está seguro de eliminarlo? (s/n): "
    ).lower()

    if confirmacion == "s":
        biblioteca.eliminar_libro(id_libro)

    else:
        print("No se eliminó el libro.")


def buscar_libros(biblioteca):

    print("\nBuscar libros")

    termino = input(
        "Ingrese título, autor o género: "
    ).strip()

    if termino == "":
        print("Debe ingresar un término de búsqueda.")
        return

    biblioteca.buscar_libros(termino)


def main():

    biblioteca = None

    try:
        # Comprobar conexión con MongoDB
        cliente.admin.command("ping")

        print("Conexión con MongoDB establecida.")

        biblioteca = Biblioteca()

        while True:

            mostrar_menu()

            opcion = input(
                "Seleccione una opción: "
            ).strip()

            if opcion == "1":
                agregar_libro(biblioteca)

            elif opcion == "2":
                actualizar_libro(biblioteca)

            elif opcion == "3":
                eliminar_libro(biblioteca)

            elif opcion == "4":
                biblioteca.listar_libros()

            elif opcion == "5":
                buscar_libros(biblioteca)

            elif opcion == "6":
                print("\nAdiós.")
                break

            else:
                print("Opción inválida.")

    except KeyboardInterrupt:
        print("\nPrograma interrumpido.")

    except ConnectionFailure as e:
        print("\nNo se pudo conectar con MongoDB:", e)

    except PyMongoError as e:
        print("\nError en MongoDB:", e)

    finally:
        if biblioteca is not None:
            biblioteca.cerrar()
        else:
            cliente.close()

        print("Conexión con la base de datos cerrada.")


if __name__ == "__main__":
    main()
