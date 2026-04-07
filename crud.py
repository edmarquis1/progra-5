import os
import tkinter as tk
from tkinter import messagebox, Listbox, Scrollbar, Entry, Button, Frame, Label, simpledialog

# -------------------- Excepción personalizada --------------------
class TareaNoEncontradaError(Exception):
    def __init__(self, mensaje):
        super().__init__(mensaje)
        self.mensaje = mensaje


# -------------------- Entidad Tarea --------------------
class Tarea:
    def __init__(self, id: int, nombre: str, completada: bool):
        self.id = id
        self.nombre = nombre
        self.completada = completada

    def to_linea(self) -> str:
        return f"{self.id}|{self.nombre}|{self.completada}"

    @staticmethod
    def from_linea(linea: str):
        partes = linea.strip().split('|')
        if len(partes) != 3:
            raise ValueError("Formato de línea inválido")
        return Tarea(int(partes[0]), partes[1], partes[2].lower() == 'true')

    def __str__(self):
        estado = "✓" if self.completada else "✗"
        return f"{self.id}. {self.nombre} [{estado}]"


# -------------------- Gestor de Tareas (CRUD + archivo) --------------------
class GestorTareas:
    def __init__(self, archivo: str = "tareas.txt"):
        self.archivo = archivo
        self.tareas = []
        self.cargar_tareas()

    def cargar_tareas(self):
        self.tareas = []
        try:
            with open(self.archivo, 'r', encoding='utf-8') as f:
                for linea in f:
                    if linea.strip():
                        try:
                            self.tareas.append(Tarea.from_linea(linea))
                        except ValueError:
                            print(f"Línea ignorada: {linea.strip()}")
        except FileNotFoundError:
            # No hay archivo, se creará al guardar
            pass
        except PermissionError:
            messagebox.showerror("Error", "No hay permisos para leer el archivo de tareas.")
        except Exception as e:
            messagebox.showerror("Error", f"Error inesperado al cargar: {e}")

    def guardar_tareas(self):
        try:
            with open(self.archivo, 'w', encoding='utf-8') as f:
                for tarea in self.tareas:
                    f.write(tarea.to_linea() + '\n')
        except PermissionError:
            messagebox.showerror("Error", "No hay permisos para escribir en el archivo.")
        except Exception as e:
            messagebox.showerror("Error", f"Error inesperado al guardar: {e}")

    def obtener_nuevo_id(self) -> int:
        return max((t.id for t in self.tareas), default=0) + 1

    def agregar_tarea(self, nombre: str) -> Tarea:
        if not nombre or nombre.strip() == "":
            raise ValueError("El nombre de la tarea no puede estar vacío")
        nueva = Tarea(self.obtener_nuevo_id(), nombre.strip(), False)
        self.tareas.append(nueva)
        self.guardar_tareas()
        return nueva

    def actualizar_tarea(self, id: int, completada: bool = None, nombre: str = None) -> Tarea:
        for t in self.tareas:
            if t.id == id:
                if completada is not None:
                    t.completada = completada
                if nombre and nombre.strip():
                    t.nombre = nombre.strip()
                self.guardar_tareas()
                return t
        raise TareaNoEncontradaError(f"No existe tarea con ID {id}")

    def eliminar_tarea(self, id: int) -> bool:
        for i, t in enumerate(self.tareas):
            if t.id == id:
                del self.tareas[i]
                self.guardar_tareas()
                return True
        raise TareaNoEncontradaError(f"No existe tarea con ID {id}")

    def listar_tareas(self):
        return self.tareas.copy()


# -------------------- Interfaz Gráfica con tkinter --------------------
class AppTareas:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestor de Tareas CRUD")
        self.root.geometry("720x720")
        self.root.resizable(False, False)

        # Eliminar el ícono por defecto (plumita) usando una imagen transparente
        blank_icon = tk.PhotoImage(width=1, height=1)
        self.root.iconphoto(True, blank_icon)
        self.blank_icon = blank_icon  # mantener referencia

        self.gestor = GestorTareas()
        self.crear_widgets()
        self.actualizar_lista()

    def crear_widgets(self):
        # Frame superior: entrada y botón agregar
        frame_superior = Frame(self.root)
        frame_superior.pack(pady=10, padx=10, fill=tk.X)

        Label(frame_superior, text="Nueva tarea:").pack(side=tk.LEFT, padx=5)
        self.entry_nombre = Entry(frame_superior, width=40)
        self.entry_nombre.pack(side=tk.LEFT, padx=5)
        btn_agregar = Button(frame_superior, text="Agregar", command=self.agregar_tarea)
        btn_agregar.pack(side=tk.LEFT, padx=5)

        # Frame medio: Listbox con scrollbar
        frame_medio = Frame(self.root)
        frame_medio.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        scrollbar = Scrollbar(frame_medio)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.lista_tareas = Listbox(frame_medio, yscrollcommand=scrollbar.set, font=("Courier", 10))
        self.lista_tareas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.lista_tareas.yview)

        # Frame inferior: botones de acción
        frame_inferior = Frame(self.root)
        frame_inferior.pack(pady=10, padx=10, fill=tk.X)

        btn_completar = Button(frame_inferior, text="Marcar como completada", command=self.completar_tarea)
        btn_completar.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)

        btn_editar = Button(frame_inferior, text="Editar tarea", command=self.editar_tarea)
        btn_editar.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)

        btn_eliminar = Button(frame_inferior, text="Eliminar tarea", command=self.eliminar_tarea)
        btn_eliminar.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)

        btn_salir = Button(frame_inferior, text="Salir", command=self.root.quit)
        btn_salir.pack(side=tk.RIGHT, padx=5)

    def actualizar_lista(self):
        """Refresca el Listbox con las tareas actuales."""
        self.lista_tareas.delete(0, tk.END)
        for tarea in self.gestor.listar_tareas():
            self.lista_tareas.insert(tk.END, str(tarea))

    def obtener_tarea_seleccionada(self):
        """Retorna el objeto Tarea correspondiente al elemento seleccionado en el Listbox."""
        seleccion = self.lista_tareas.curselection()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Por favor, seleccione una tarea de la lista.")
            return None
        texto = self.lista_tareas.get(seleccion[0])
        try:
            id_str = texto.split('.')[0]
            id_tarea = int(id_str)
            for t in self.gestor.listar_tareas():
                if t.id == id_tarea:
                    return t
        except (IndexError, ValueError):
            messagebox.showerror("Error", "No se pudo identificar la tarea seleccionada.")
            return None

    def agregar_tarea(self):
        nombre = self.entry_nombre.get()
        try:
            self.gestor.agregar_tarea(nombre)
            self.entry_nombre.delete(0, tk.END)
            self.actualizar_lista()
            messagebox.showinfo("Éxito", "Tarea agregada correctamente.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error inesperado: {e}")

    def completar_tarea(self):
        tarea = self.obtener_tarea_seleccionada()
        if tarea is None:
            return
        try:
            if tarea.completada:
                messagebox.showinfo("Información", "La tarea ya está completada.")
                return
            self.gestor.actualizar_tarea(tarea.id, completada=True)
            self.actualizar_lista()
            messagebox.showinfo("Éxito", f"Tarea '{tarea.nombre}' marcada como completada.")
        except TareaNoEncontradaError as e:
            messagebox.showerror("Error", e.mensaje)
        except Exception as e:
            messagebox.showerror("Error", f"Error inesperado: {e}")

    def editar_tarea(self):
        """Permite editar el nombre de la tarea seleccionada."""
        tarea = self.obtener_tarea_seleccionada()
        if tarea is None:
            return
        nuevo_nombre = simpledialog.askstring("Editar tarea", f"Nuevo nombre para '{tarea.nombre}':", parent=self.root)
        if nuevo_nombre is not None:
            try:
                self.gestor.actualizar_tarea(tarea.id, nombre=nuevo_nombre)
                self.actualizar_lista()
                messagebox.showinfo("Éxito", f"Tarea actualizada a '{nuevo_nombre}'.")
            except TareaNoEncontradaError as e:
                messagebox.showerror("Error", e.mensaje)
            except ValueError as e:
                messagebox.showerror("Error", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"Error inesperado: {e}")

    def eliminar_tarea(self):
        tarea = self.obtener_tarea_seleccionada()
        if tarea is None:
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar la tarea '{tarea.nombre}'?"):
            try:
                self.gestor.eliminar_tarea(tarea.id)
                self.actualizar_lista()
                messagebox.showinfo("Éxito", "Tarea eliminada correctamente.")
            except TareaNoEncontradaError as e:
                messagebox.showerror("Error", e.mensaje)
            except Exception as e:
                messagebox.showerror("Error", f"Error inesperado: {e}")


# -------------------- Punto de entrada --------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = AppTareas(root)
    root.mainloop()