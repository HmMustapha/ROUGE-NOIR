import tkinter as tk
import math
import time
from tkinter import Canvas


RED = 1
BLACK = 0

# Animation constants
ANIMATION_STEPS = 20
ANIMATION_DELAY = 30  # ms

class Node:
    def __init__(self, key, color=RED, left=None, right=None, parent=None):
        self.key = key
        self.color = color
        self.left = left
        self.right = right
        self.parent = parent


class RedBlackTree:
    def __init__(self):
        self.NIL = Node(key=None, color=BLACK)
        self.root = self.NIL


    
    # ROTATION GAUCHE
    def rotate_left(self, x):
        y = x.right
        x.right = y.left

        if y.left != self.NIL:
            y.left.parent = x

        y.parent = x.parent

        if x.parent == self.NIL:
            self.root = y
        elif x == x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y

        y.left = x
        x.parent = y

    # ROTATION DROITE
    def rotate_right(self, x):
        y = x.left
        x.left = y.right

        if y.right != self.NIL:
            y.right.parent = x

        y.parent = x.parent

        if x.parent == self.NIL:
            self.root = y
        elif x == x.parent.right:
            x.parent.right = y
        else:
            x.parent.left = y

        y.right = x
        x.parent = y

    # INSERTION
    def insert(self, key):
        new_node = Node(key, color=RED, left=self.NIL, right=self.NIL)
        parent = self.NIL
        current = self.root

        while current != self.NIL:
            parent = current
            if new_node.key < current.key:
                current = current.left
            else:
                current = current.right

        new_node.parent = parent

        if parent == self.NIL:
            self.root = new_node
        elif new_node.key < parent.key:
            parent.left = new_node
        else:
            parent.right = new_node

        if new_node.parent == self.NIL:
            new_node.color = BLACK
            return

        if new_node.parent.parent == self.NIL:
            return

        self.fix_insert(new_node)

    # FIX INSERT
    def fix_insert(self, k):
        while k.parent.color == RED:
            if k.parent == k.parent.parent.left:
                uncle = k.parent.parent.right

                if uncle.color == RED:
                    k.parent.color = BLACK
                    uncle.color = BLACK
                    k.parent.parent.color = RED
                    k = k.parent.parent
                else:
                    if k == k.parent.right:
                        k = k.parent
                        self.rotate_left(k)

                    k.parent.color = BLACK
                    k.parent.parent.color = RED
                    self.rotate_right(k.parent.parent)

            else:
                uncle = k.parent.parent.left

                if uncle.color == RED:
                    k.parent.color = BLACK
                    uncle.color = BLACK
                    k.parent.parent.color = RED
                    k = k.parent.parent
                else:
                    if k == k.parent.left:
                        k = k.parent
                        self.rotate_right(k)

                    k.parent.color = BLACK
                    k.parent.parent.color = RED
                    self.rotate_left(k.parent.parent)

        self.root.color = BLACK

    # MINIMUM
    def minimum(self, node):
        while node.left != self.NIL:
            node = node.left
        return node

    # TRANSPLANT
    def transplant(self, u, v):
        if u.parent == self.NIL:
            self.root = v
        elif u == u.parent.left:
            u.parent.left = v
        else:
            u.parent.right = v

        v.parent = u.parent

    # DELETE
    def delete(self, key):
        node = self.root
        while node != self.NIL and node.key != key:
            if key < node.key:
                node = node.left
            else:
                node = node.right

        if node == self.NIL:
            print("Valeur non trouvée :", key)
            return

        y = node
        y_original_color = y.color

        if node.left == self.NIL:
            x = node.right
            self.transplant(node, node.right)

        elif node.right == self.NIL:
            x = node.left
            self.transplant(node, node.left)

        else:
            y = self.minimum(node.right)
            y_original_color = y.color
            x = y.right

            if y.parent == node:
                x.parent = y
            else:
                self.transplant(y, y.right)
                y.right = node.right
                y.right.parent = y

            self.transplant(node, y)
            y.left = node.left
            y.left.parent = y
            y.color = node.color

        if y_original_color == BLACK:
            self.fix_delete(x)

    # FIX DELETE
    def fix_delete(self, x):
        while x != self.root and x.color == BLACK:
            if x == x.parent.left:
                s = x.parent.right

                if s.color == RED:
                    s.color = BLACK
                    x.parent.color = RED
                    self.rotate_left(x.parent)
                    s = x.parent.right

                if s.left.color == BLACK and s.right.color == BLACK:
                    s.color = RED
                    x = x.parent
                else:
                    if s.right.color == BLACK:
                        s.left.color = BLACK
                        s.color = RED
                        self.rotate_right(s)
                        s = x.parent.right

                    s.color = x.parent.color
                    x.parent.color = BLACK
                    s.right.color = BLACK
                    self.rotate_left(x.parent)
                    x = self.root

            else:
                s = x.parent.left

                if s.color == RED:
                    s.color = BLACK
                    x.parent.color = RED
                    self.rotate_right(x.parent)
                    s = x.parent.left

                if s.right.color == BLACK and s.left.color == BLACK:
                    s.color = RED
                    x = x.parent
                else:
                    if s.left.color == BLACK:
                        s.right.color = BLACK
                        s.color = RED
                        self.rotate_left(s)
                        s = x.parent.left

                    s.color = x.parent.color
                    x.parent.color = BLACK
                    s.left.color = BLACK
                    self.rotate_right(x.parent)
                    x = self.root

        x.color = BLACK


# ============================================
# === INTERFACE GRAPHIQUE TKINTER ============
# ============================================

class RBT_GUI:
    def __init__(self, tree):
        self.tree = tree
        self.animated_nodes = {}  # {node_id: (start_x, start_y, end_x, end_y, progress, color)}
        self.highlighted_node = None
        self.animation_running = False

        self.window = tk.Tk()
        self.window.title("Arbre Rouge-Noir")
        self.window.geometry("1200x700")
        self.window.config(bg="#0f0f0f")

        # Titre
        title_frame = tk.Frame(self.window, bg="#1a1a1a", height=50)
        title_frame.pack(fill=tk.X, padx=0, pady=0)
        tk.Label(title_frame, text="Arbre Rouge-Noir", font=("Arial", 18, "bold"), 
                 bg="#1a1a1a", fg="#ff6b6b").pack(pady=10)

        # zone canvas
        self.canvas = tk.Canvas(self.window, bg="#1e1e1e", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.canvas.bind("<Motion>", self.on_mouse_move)

        # zone input - styled
        frame = tk.Frame(self.window, bg="#1a1a1a")
        frame.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(frame, text="Valeur:", font=("Arial", 12), bg="#1a1a1a", fg="#ffffff").pack(side=tk.LEFT, padx=5)
        
        self.entry = tk.Entry(frame, width=10, font=("Arial", 12), bg="#2d2d2d", fg="#ffffff", 
                             insertbackground="white", relief=tk.FLAT, bd=3)
        self.entry.pack(side=tk.LEFT, padx=5)
        self.entry.bind("<Return>", lambda e: self.insert())

        btn_insert = tk.Button(frame, text="➕ Insérer", command=self.insert, 
                              bg="#4CAF50", fg="white", font=("Arial", 11, "bold"), 
                              relief=tk.FLAT, padx=15, pady=5)
        btn_insert.pack(side=tk.LEFT, padx=5)

        btn_delete = tk.Button(frame, text="❌ Supprimer", command=self.delete,
                              bg="#f44336", fg="white", font=("Arial", 11, "bold"),
                              relief=tk.FLAT, padx=15, pady=5)
        btn_delete.pack(side=tk.LEFT, padx=5)

        btn_clear = tk.Button(frame, text="🔄 Réinitialiser", command=self.clear_tree,
                             bg="#2196F3", fg="white", font=("Arial", 11, "bold"),
                             relief=tk.FLAT, padx=15, pady=5)
        btn_clear.pack(side=tk.LEFT, padx=5)

        # Info label
        self.info_label = tk.Label(self.window, text="", font=("Arial", 10), 
                                   bg="#0f0f0f", fg="#888888")
        self.info_label.pack()

        self.window.after(200, self.draw)
        self.window.mainloop()

    # ---- ACTIONS ----
    def insert(self):
        try:
            val = int(self.entry.get())
            if val not in [node.key for node in self.get_all_nodes()]:
                self.tree.insert(val)
                self.entry.delete(0, tk.END)
                self.animate_draw()
                self.info_label.config(text=f"✓ Valeur {val} insérée")
            else:
                self.info_label.config(text=f"✗ Valeur {val} existe déjà")
        except ValueError:
            self.info_label.config(text="✗ Entrez un nombre valide")
        except:
            self.info_label.config(text="✗ Erreur")

    def delete(self):
        try:
            val = int(self.entry.get())
            self.tree.delete(val)
            self.entry.delete(0, tk.END)
            self.animate_draw()
            self.info_label.config(text=f"✓ Valeur {val} supprimée")
        except ValueError:
            self.info_label.config(text="✗ Entrez un nombre valide")
        except:
            self.info_label.config(text="✗ Valeur non trouvée")

    def clear_tree(self):
        self.tree.root = self.tree.NIL
        self.entry.delete(0, tk.END)
        self.draw()
        self.info_label.config(text="🔄 Arbre réinitialisé")

    def get_all_nodes(self):
        """Récupère tous les noeuds de l'arbre"""
        nodes = []
        def traverse(node):
            if node != self.tree.NIL:
                nodes.append(node)
                traverse(node.left)
                traverse(node.right)
        traverse(self.tree.root)
        return nodes

    def on_mouse_move(self, event):
        """Détecte quand la souris passe sur un noeud"""
        self.highlighted_node = self.get_node_at_pos(event.x, event.y)

    def get_node_at_pos(self, x, y, node=None, sx=None, sy=None, dx=None):
        """Retourne le noeud à la position (x, y) du canvas"""
        if node is None:
            node = self.tree.root
            sx = self.canvas.winfo_width() / 2
            sy = 40
            dx = 150
        
        if node == self.tree.NIL:
            return None

        # Vérifier si la souris est sur ce noeud
        dist = math.sqrt((x - sx) ** 2 + (y - sy) ** 2)
        if dist <= 25:
            return node

        result = None
        if node.left != self.tree.NIL:
            result = self.get_node_at_pos(x, y, node.left, sx - dx, sy + 90, dx / 2)
        if result is None and node.right != self.tree.NIL:
            result = self.get_node_at_pos(x, y, node.right, sx + dx, sy + 90, dx / 2)

        return result

    # ---- DESSIN ----
    def draw_node(self, node, x, y, dx):
        if node == self.tree.NIL:
            return

        # Dessiner les branches avec gradient
        line_color = "#444444"
        
        if node.left != self.tree.NIL:
            end_x, end_y = x - dx, y + 90
            self.canvas.create_line(x, y, end_x, end_y, fill=line_color, width=2)
            self.draw_node(node.left, end_x, end_y, dx / 2)

        if node.right != self.tree.NIL:
            end_x, end_y = x + dx, y + 90
            self.canvas.create_line(x, y, end_x, end_y, fill=line_color, width=2)
            self.draw_node(node.right, end_x, end_y, dx / 2)

        # Dessiner le noeud avec effet d'ombre
        radius = 25
        
        # Ombre
        self.canvas.create_oval(x - radius - 2, y - radius + 2, 
                               x + radius + 2, y + radius + 4,
                               fill="#222222", outline="")

        # Couleur du noeud
        if node.color == RED:
            node_color = "#ff6b6b"
            text_color = "#ffffff"
        else:
            node_color = "#2d2d2d"
            text_color = "#ffffff"

        # Effet de surbrillance si souris dessus
        border_color = "#ffeb3b" if node == self.highlighted_node else node_color
        border_width = 3 if node == self.highlighted_node else 2

        # Noeud
        self.canvas.create_oval(x - radius, y - radius, x + radius, y + radius,
                               fill=node_color, outline=border_color, width=border_width)

        # Texte
        self.canvas.create_text(x, y, text=str(node.key), fill=text_color,
                               font=("Arial", 13, "bold"))

    def draw(self):
        """Dessine l'arbre sans animation"""
        self.canvas.delete("all")
        if self.tree.root != self.tree.NIL:
            width = self.canvas.winfo_width()
            if width <= 1:
                width = 1200
            self.draw_node(self.tree.root, width / 2, 40, 150)

    def animate_draw(self):
        """Lance une animation de redraw"""
        if not self.animation_running:
            self.animation_running = True
            self.animate_frame(0)

    def animate_frame(self, frame):
        """Anime le redraw du canvas"""
        if frame <= ANIMATION_STEPS:
            self.canvas.delete("all")
            if self.tree.root != self.tree.NIL:
                width = self.canvas.winfo_width()
                if width <= 1:
                    width = 1200
                # Effet de fade-in progressive
                self.draw_node(self.tree.root, width / 2, 40, 150)
            
            self.window.after(ANIMATION_DELAY, lambda: self.animate_frame(frame + 1))
        else:
            self.animation_running = False
            self.draw()


# lancer
if __name__ == "__main__":
    T = RedBlackTree()
    RBT_GUI(T)