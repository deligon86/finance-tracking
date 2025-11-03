import math
import random
from kivy.properties import (
    ListProperty, ColorProperty, BooleanProperty,
    NumericProperty
)
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.graphics import (
    Line, Color, Rectangle
)
import numpy as np
from scipy.interpolate import CubicSpline


def interpolate_points(x, y, num_points=100, combine=False):
    cs = CubicSpline(x, y)
    x_new = np.linspace(min(x), max(x), num_points)
    y_new = cs(x_new)
    return x_new, y_new if not combine else np.column_stack((x_new, y_new)).flatten()


def comb(n, k):
    return math.factorial(n) / (math.factorial(k) * math.factorial(n - k))


def bezier_curve(points, num_points):
    t = np.linspace(0, 1, num_points)
    n = len(points) - 1
    curve = np.zeros((num_points, 2))
    for i in range(n + 1):
        curve += np.outer(comb(n, i) * (t ** i) * ((1 - t) ** (n - i)), points[i])

    return curve[:, 0], curve[:, 1]


class WaveChart(MDBoxLayout):
    y_values = ListProperty([])
    color = ColorProperty((.2, .2, .9, 1))
    lower_color = ColorProperty([1, .6, .4, .2])
    wave_block_color = ColorProperty([.5, .7, .6, .3])
    update_chart = BooleanProperty(False)
    line_size = NumericProperty(2)
    use_wave_block = BooleanProperty(False)
    """
    y_values must be [[values 1], [values 2], ...] for comparison of different items
    
    """
    line_created = BooleanProperty(False)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.theme_bg_color = "Custom"
        self.lines = []
        self._num_points = len(self.y_values)
        self.create_line(None, self.y_values)

        self.bind(update_chart=self.on_update_chart,
                  y_values=self.create_line,
                  size=self.on_size,
                  color=self.on_color,
                  lower_color=self.on_color)


    def on_color(self, *args):
        self.on_update_chart(None, self.y_values)

    def generate_color(self, alpha=1):
        return [random.random(), random.random(), random.random(), alpha]

    def create_line(self, instance, values):
        """
        :return:
        """
        if values:
            if not self.line_created:
                max_points = [len(values_) for values_ in values]
                self._num_points = max(max_points)
                try:
                    with self.canvas:
                        alpha = np.linspace(0.5, 1.0, len(values))
                        for idx in range(len(values)):
                            # first line dorminant
                            if idx < 1:
                                Color(*self.color)
                                line = Line(points=[], width=self.line_size)
                                self.lines.append(line)
                            elif idx == 1:
                                Color(*self.lower_color)
                                line = Line(points=[], width=self.line_size)
                                self.lines.append(line)
                            else:
                                Color(*self.generate_color(alpha=alpha[idx]))
                                line = Line(points=[], width=self.line_size)
                                self.lines.append(line)
                        if self.use_wave_block:
                            self.wave_block_canvas_color = Color(*self.wave_block_color)
                            self.wave_block = Line(points=[], width=self.line_size)
                    
                    self.line_created = True
                except Exception as e:
                    print("Error creating wave lines: ", e)
            else:
                self.update_chart = True

    def on_size(self, instance, value):
        """
        :param instance:
        :param value:
        :return:
        """
        self.on_update_chart(None, True)

    def on_update_chart(self, instance, update):
        """
        :param instance:
        :param update:
        :return:
        """
        if update:
            if not self.line_created:
                if not self.y_values:
                    return

                self.create_line(None, self.y_values)
            #points = []
            #bar_width = self.width / self._num_points 
            max_value = np.max(self.y_values)
            if max_value == 0:
                max_value = 1
            """
            mv = height
            v = ? v * heigth / mv
            """
            """for idx, value in enumerate(self.y_values):
                x = self.x + idx * bar_width + (bar_width * (1/4))
                #y = self.y + self.height - value
                #y = min(max(self.y, y), self.y + self.height)
                norm_val = value / max_value if max_value != 0 else 0
                #ht = value * self.height / max_value
                y = self.y + (1 - norm_val) * self.height
                y = min(max(self.y, y), self.y + self.height)
                print(x, y)
                points.extend([x, y])
            
            self.line.points = points
            """
            if hasattr(self, 'lines'):
                flat = None
                for idx, values in enumerate(self.y_values):
                    x_vals = np.linspace(self.x+5, self.x + self.width - 5, self._num_points)  # with padding of 5
                    y_vals = [(self.y + (1 - (val / max_value)) * self.height) for val in values]

                    b_points = np.column_stack((x_vals, y_vals))
                    bp_x, bp_y = bezier_curve(b_points, 200)
                    # convert to list
                    points = list(zip(bp_x, bp_y))
                    flat = [point for sub in points for point in sub]
                    self.lines[idx].points = points
                
                if self.use_wave_block:
                    # wave fill
                    lower_fill_points = []
                    cy = self.y + self.height / 2
                    for i in range(0, len(flat), 2):
                        x, y = flat[i], flat[i + 1]
                        if y >= cy:
                            lower_fill_points.extend([x, y-4])
                        else:
                            lower_fill_points.extend([x, self.y-4])
                            lower_fill_points.extend([x, y-4])

                    lower_fill_points.extend([flat[-2], self.y-4])
                    if hasattr(self, 'wave_block'):
                        self.wave_block.points = lower_fill_points

                    try:
                        with self.canvas:
                            self.wave_block_canvas_color = self.wave_block_color
                            self.wave_block.points = lower_fill_points
                    except:
                        pass

if __name__ == "__main__":
    from kivymd.app import MDApp


    class Sample(MDApp):

        def build(self):
            parent = MDBoxLayout()
            y_values = [random.randrange(100, 400) for _ in range(100)]
            wc = WaveChart(
                   y_values=y_values, color=[0, 1, 0, 1])
            wc.update_chart = True
            parent.add_widget(wc)
            return parent


    Sample().run()
