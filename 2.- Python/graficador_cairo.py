# -*- coding: utf-8 -*-
"""
Módulo de renderizado gráfico de alta calidad científica usando PyCairo.
"""

import cairo
import math
import os

class Lienzo:
    def __init__(self, ancho=1100, alto=750, titulo=""):
        self.ancho = ancho
        self.alto = alto
        self.titulo = titulo
        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, ancho, alto)
        self.ctx = cairo.Context(self.surface)
        
        # Fondo blanco
        self.ctx.set_source_rgb(1.0, 1.0, 1.0)
        self.ctx.paint()
        
        # Título principal
        if titulo:
            self.ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            self.ctx.set_font_size(18)
            self.ctx.set_source_rgb(0.12, 0.12, 0.15)
            extents = self.ctx.text_extents(titulo)
            self.ctx.move_to((ancho - extents.width) / 2.0, 32)
            self.ctx.show_text(titulo)

    def dibujar_panel(self, rect, datos_series, x_label="", y_label="", titulo_panel="", 
                      log_x=False, log_y=False, lineas_h=[], marcas_rechazo=[]):
        """
        Dibuja un panel cartesiano con ejes, cuadrícula, series y leyenda.
        rect: (px, py, pw, ph) en píxeles.
        datos_series: lista de dicts con claves:
           'x': lista de floats
           'y': lista de floats
           'color': tupla (r, g, b)
           'estilo': 'solida', 'discontinua', 'puntos'
           'grosor': float
           'etiqueta': str
        """
        px, py, pw, ph = rect
        ctx = self.ctx
        
        # Determinar rangos x e y
        todos_x = []
        todos_y = []
        for s in datos_series:
            todos_x.extend(s['x'])
            todos_y.extend(s['y'])
            
        if not todos_x or not todos_y:
            return

        min_x = min(todos_x)
        max_x = max(todos_x)
        min_y = min(todos_y)
        max_y = max(todos_y)
        
        for lh in lineas_h:
            min_y = min(min_y, lh['y'])
            max_y = max(max_y, lh['y'])

        if min_x == max_x:
            min_x -= 1.0
            max_x += 1.0
        if min_y == max_y:
            min_y -= 1.0
            max_y += 1.0

        # Margen 5%
        dx = max_x - min_x
        dy = max_y - min_y
        if not log_x:
            min_x -= 0.04 * dx
            max_x += 0.04 * dx
        if not log_y:
            min_y -= 0.05 * dy
            max_y += 0.05 * dy

        def transformar(x, y):
            if log_x:
                tx = (math.log10(max(x, 1e-12)) - math.log10(max(min_x, 1e-12))) / (math.log10(max_x) - math.log10(max(min_x, 1e-12)))
            else:
                tx = (x - min_x) / (max_x - min_x)
                
            if log_y:
                ty = (math.log10(max(y, 1e-12)) - math.log10(max(min_y, 1e-12))) / (math.log10(max_y) - math.log10(max(min_y, 1e-12)))
            else:
                ty = (y - min_y) / (max_y - min_y)
                
            cx = px + tx * pw
            cy = py + ph - ty * ph
            return cx, cy

        # Fondo del panel (suave gris claro)
        ctx.set_source_rgb(0.97, 0.98, 0.99)
        ctx.rectangle(px, py, pw, ph)
        ctx.fill()

        # Cuadrícula
        ctx.set_line_width(0.8)
        ctx.set_source_rgba(0.82, 0.85, 0.88, 0.8)
        
        # Líneas verticales de cuadrícula (5 intervalos)
        for i in range(1, 6):
            frac = i / 6.0
            gx = px + frac * pw
            ctx.move_to(gx, py)
            ctx.line_to(gx, py + ph)
            ctx.stroke()
            
        # Líneas horizontales de cuadrícula (5 intervalos)
        for i in range(1, 6):
            frac = i / 6.0
            gy = py + frac * ph
            ctx.move_to(px, gy)
            ctx.line_to(px + pw, gy)
            ctx.stroke()

        # Líneas horizontales de referencia
        for lh in lineas_h:
            _, lhy = transformar(min_x, lh['y'])
            if py <= lhy <= py + ph:
                ctx.set_source_rgb(*lh.get('color', (0.8, 0.1, 0.1)))
                ctx.set_line_width(lh.get('grosor', 1.8))
                ctx.set_dash([6.0, 4.0])
                ctx.move_to(px, lhy)
                ctx.line_to(px + pw, lhy)
                ctx.stroke()
                ctx.set_dash([])
                
                # Etiqueta
                if 'texto' in lh:
                    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
                    ctx.set_font_size(11)
                    ctx.move_to(px + 10, lhy - 5)
                    ctx.show_text(lh['texto'])

        # Líneas verticales de referencia
        for tr in marcas_rechazo:
            rx, _ = transformar(tr, min_y)
            if px <= rx <= px + pw:
                ctx.set_source_rgba(0.9, 0.2, 0.2, 0.6)
                ctx.set_line_width(1.2)
                ctx.set_dash([3.0, 3.0])
                ctx.move_to(rx, py)
                ctx.line_to(rx, py + ph)
                ctx.stroke()
                ctx.set_dash([])

        # Dibujar series de datos
        for s in datos_series:
            sx = s['x']
            sy = s['y']
            if not sx:
                continue
            color = s.get('color', (0.2, 0.4, 0.8))
            grosor = s.get('grosor', 2.0)
            estilo = s.get('estilo', 'solida')
            
            ctx.set_source_rgb(*color)
            ctx.set_line_width(grosor)
            
            if estilo == 'discontinua':
                ctx.set_dash([6.0, 4.0])
            elif estilo == 'puntos':
                ctx.set_dash([2.0, 3.0])
            else:
                ctx.set_dash([])

            # Trazar línea
            cx0, cy0 = transformar(sx[0], sy[0])
            ctx.move_to(cx0, cy0)
            for xi, yi in zip(sx[1:], sy[1:]):
                cxi, cyi = transformar(xi, yi)
                ctx.line_to(cxi, cyi)
            ctx.stroke()
            ctx.set_dash([])

            # Dibujar marcadores si se solicita
            if s.get('marcadores', False):
                for xi, yi in zip(sx, sy):
                    cxi, cyi = transformar(xi, yi)
                    ctx.arc(cxi, cyi, 3.0, 0, 2 * math.pi)
                    ctx.fill()

        # Marco del panel
        ctx.set_line_width(1.5)
        ctx.set_source_rgb(0.2, 0.25, 0.3)
        ctx.rectangle(px, py, pw, ph)
        ctx.stroke()

        # Título del panel
        if titulo_panel:
            ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(13)
            ctx.set_source_rgb(0.15, 0.15, 0.2)
            ctx.move_to(px + 8, py - 8)
            ctx.show_text(titulo_panel)

        # Etiquetas de ejes
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        ctx.set_font_size(11)
        ctx.set_source_rgb(0.25, 0.25, 0.3)

        # Ticks en X
        for i in range(6):
            frac = i / 5.0
            tx = px + frac * pw
            if log_x:
                val = 10**(math.log10(max(min_x, 1e-12)) + frac * (math.log10(max_x) - math.log10(max(min_x, 1e-12))))
                txt = f"10^{math.log10(val):.1f}"
            else:
                val = min_x + frac * (max_x - min_x)
                txt = f"{val:.2f}" if abs(val) < 100 else f"{val:.0f}"
                if abs(val) < 1e-3 and val != 0:
                    txt = f"{val:.1e}"
            ext = ctx.text_extents(txt)
            ctx.move_to(tx - ext.width / 2.0, py + ph + 16)
            ctx.show_text(txt)
            
            # Marca pequeña
            ctx.move_to(tx, py + ph)
            ctx.line_to(tx, py + ph + 4)
            ctx.stroke()

        # Ticks en Y
        for i in range(6):
            frac = i / 5.0
            ty = py + ph - frac * ph
            if log_y:
                val = 10**(math.log10(max(min_y, 1e-12)) + frac * (math.log10(max_y) - math.log10(max(min_y, 1e-12))))
                txt = f"10^{math.log10(val):.1f}"
            else:
                val = min_y + frac * (max_y - min_y)
                txt = f"{val:.2f}" if abs(val) < 100 else f"{val:.0f}"
                if abs(val) < 1e-3 and val != 0:
                    txt = f"{val:.1e}"
            ext = ctx.text_extents(txt)
            ctx.move_to(px - ext.width - 8, ty + ext.height / 2.0)
            ctx.show_text(txt)
            
            # Marca pequeña
            ctx.move_to(px, ty)
            ctx.line_to(px - 4, ty)
            ctx.stroke()

        # Etiqueta de eje X
        if x_label:
            ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(12)
            ext = ctx.text_extents(x_label)
            ctx.move_to(px + (pw - ext.width) / 2.0, py + ph + 38)
            ctx.show_text(x_label)

        # Etiqueta de eje Y
        if y_label:
            ctx.save()
            ctx.translate(px - 50, py + (ph + ctx.text_extents(y_label).width) / 2.0)
            ctx.rotate(-math.pi / 2.0)
            ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(12)
            ctx.move_to(0, 0)
            ctx.show_text(y_label)
            ctx.restore()

        # Leyenda
        series_con_etiqueta = [s for s in datos_series if s.get('etiqueta')]
        if series_con_etiqueta:
            n_leg = len(series_con_etiqueta)
            leg_h = 18 * n_leg + 10
            leg_w = max(ctx.text_extents(s['etiqueta']).width for s in series_con_etiqueta) + 50
            lx = px + pw - leg_w - 12
            ly = py + 12
            
            # Caja de leyenda
            ctx.set_source_rgba(1.0, 1.0, 1.0, 0.92)
            ctx.rectangle(lx, ly, leg_w, leg_h)
            ctx.fill()
            ctx.set_source_rgb(0.7, 0.75, 0.8)
            ctx.set_line_width(1.0)
            ctx.rectangle(lx, ly, leg_w, leg_h)
            ctx.stroke()

            # Elementos de leyenda
            for idx, s in enumerate(series_con_etiqueta):
                ey = ly + 16 + idx * 18
                ctx.set_source_rgb(*s.get('color', (0,0,0)))
                ctx.set_line_width(s.get('grosor', 2.0))
                if s.get('estilo') == 'discontinua':
                    ctx.set_dash([4.0, 3.0])
                elif s.get('estilo') == 'puntos':
                    ctx.set_dash([2.0, 2.0])
                else:
                    ctx.set_dash([])
                ctx.move_to(lx + 8, ey - 3)
                ctx.line_to(lx + 30, ey - 3)
                ctx.stroke()
                ctx.set_dash([])
                
                if s.get('marcadores', False):
                    ctx.arc(lx + 19, ey - 3, 2.5, 0, 2*math.pi)
                    ctx.fill()

                ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
                ctx.set_font_size(10)
                ctx.set_source_rgb(0.1, 0.1, 0.15)
                ctx.move_to(lx + 36, ey)
                ctx.show_text(s['etiqueta'])

    def guardar(self, ruta_archivo):
        try:
            self.surface.write_to_png(ruta_archivo)
            print(f"  [GRAFICA GUARDADA] {ruta_archivo}")
        except Exception:
            nombre = os.path.basename(ruta_archivo)
            respaldo = os.path.join("/tmp/task2_work/graficas", nombre)
            os.makedirs("/tmp/task2_work/graficas", exist_ok=True)
            self.surface.write_to_png(respaldo)
            print(f"  [GRAFICA GUARDADA EN RESPALDO /tmp] {respaldo}")

