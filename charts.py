"""
世界上最好的PPT排版引擎 - 图表渲染
基于 matplotlib 生成专业级图表，配色自动匹配设计系统。

支持：柱状图 / 饼图(环形) / 折线图 / 面积图
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np
from io import BytesIO
from pathlib import Path

from design_system import PALETTES, lighten, darken


def _hex_to_mpl(hex_color: str):
    """hex颜色转matplotlib RGB元组(0-1)"""
    h = hex_color.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255)


def _format_value(val):
    """智能数字格式化"""
    if isinstance(val, (int, float)):
        if abs(val) >= 1_000_000:
            return f'{val/1_000_000:.1f}M'
        elif abs(val) >= 1_000:
            return f'{val/1_000:.1f}K'
        elif isinstance(val, float):
            return f'{val:.1f}'
        else:
            return f'{val:,}'
    return str(val)


# ============================================================
# Chart Builder
# ============================================================

class ChartBuilder:
    """
    专业图表生成器

    用法:
        cb = ChartBuilder("deep_ocean")
        cb.bar_chart(["A","B","C"], [10,20,15], title="Revenue", output_path="bar.png")
        cb.pie_chart(["A","B","C"], [40,35,25], title="Share", output_path="pie.png")
    """

    def __init__(self, theme: str = "deep_ocean"):
        self.colors = PALETTES[theme]
        self._setup()

    def _setup(self):
        """配置全局matplotlib样式"""
        mpl.rcParams.update({
            'font.family': 'sans-serif',
            'font.sans-serif': ['Microsoft YaHei', 'SimHei', 'DejaVu Sans'],
            'font.size': 12,
            'axes.spines.top': False,
            'axes.spines.right': False,
            'axes.edgecolor': '#E0E0EE',
            'axes.linewidth': 0.8,
            'grid.color': '#E0E0EE',
            'grid.linewidth': 0.5,
            'grid.alpha': 0.5,
            'xtick.color': '#8888AA',
            'ytick.color': '#8888AA',
            'xtick.labelsize': 11,
            'ytick.labelsize': 11,
            'figure.facecolor': 'white',
            'axes.facecolor': 'white',
            'savefig.facecolor': 'white',
            'savefig.transparent': False,
            'savefig.bbox': 'tight',
            'savefig.pad_inches': 0.3,
        })

    def _palette(self, n: int = 6):
        """生成n个和谐的颜色"""
        accent = self.colors.accent
        primary = self.colors.primary
        base = [
            accent,
            lighten(accent, 0.15),
            primary,
            lighten(primary, 0.15),
            lighten(accent, 0.35),
            lighten(primary, 0.35),
            lighten(accent, 0.55),
            lighten(primary, 0.55),
        ]
        return [_hex_to_mpl(c) for c in base[:max(n, 1)]]

    def _save(self, fig, output_path=None, dpi=200):
        """保存图表到文件或BytesIO"""
        if output_path:
            fig.savefig(output_path, dpi=dpi)
            plt.close(fig)
            return output_path
        else:
            buf = BytesIO()
            fig.savefig(buf, format='png', dpi=dpi)
            plt.close(fig)
            buf.seek(0)
            return buf

    # ================================================================
    # Bar Chart
    # ================================================================

    def bar_chart(self, labels, values, title="", horizontal=False,
                  colors=None, figsize=(8, 4.5), dpi=200, output_path=None):
        """
        柱状图

        labels: 类别标签列表
        values: 数值列表
        horizontal: True=水平柱状图
        """
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        n = len(labels)
        palette = colors or self._palette(n)
        text_on_light = _hex_to_mpl(self.colors.text_on_light)

        if horizontal:
            bars = ax.barh(range(n), values, color=palette, height=0.55,
                           edgecolor='white', linewidth=0.5)
            ax.set_yticks(range(n))
            ax.set_yticklabels(labels)
            ax.invert_yaxis()

            for bar, val in zip(bars, values):
                w = bar.get_width()
                ax.text(w + max(values) * 0.02,
                        bar.get_y() + bar.get_height() / 2,
                        _format_value(val), va='center', fontsize=11,
                        color=text_on_light, fontweight='bold')
            ax.set_xlim(0, max(values) * 1.25)
        else:
            bars = ax.bar(range(n), values, color=palette, width=0.55,
                          edgecolor='white', linewidth=0.5)
            ax.set_xticks(range(n))
            ax.set_xticklabels(labels)

            for bar, val in zip(bars, values):
                ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + max(values) * 0.02,
                        _format_value(val), ha='center', fontsize=11,
                        color=text_on_light, fontweight='bold')
            ax.set_ylim(0, max(values) * 1.2)

        ax.grid(axis='x' if horizontal else 'y', alpha=0.3)

        if title:
            ax.set_title(title, fontsize=16, fontweight='bold',
                         color=text_on_light, pad=12, loc='left')

        plt.tight_layout()
        return self._save(fig, output_path, dpi)

    # ================================================================
    # Pie / Donut Chart
    # ================================================================

    def pie_chart(self, labels, values, title="", donut=True,
                  colors=None, figsize=(5.5, 5.5), dpi=200, output_path=None):
        """
        饼图/环形图

        donut: True=环形图, False=实心饼图
        """
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        n = len(labels)
        palette = colors or self._palette(n)
        total = sum(values)

        wedges, texts, autotexts = ax.pie(
            values,
            labels=None,
            colors=palette,
            autopct='',
            startangle=90,
            pctdistance=0.78 if donut else 0.5,
            wedgeprops=dict(width=0.42, edgecolor='white', linewidth=2) if donut
            else dict(edgecolor='white', linewidth=2),
        )

        # 外部标签 + 百分比
        for i, (wedge, label) in enumerate(zip(wedges, labels)):
            ang = (wedge.theta2 - wedge.theta1) / 2 + wedge.theta1
            x = np.cos(np.deg2rad(ang))
            y = np.sin(np.deg2rad(ang))
            pct = values[i] / total * 100

            ha = 'left' if x >= 0 else 'right'
            label_dist = 1.35 if donut else 1.15
            ax.text(x * label_dist, y * label_dist,
                    f'{label}\n{_format_value(values[i])} ({pct:.0f}%)',
                    ha=ha, va='center', fontsize=10,
                    color=_hex_to_mpl(self.colors.text_on_light))

        # 中心文字(环形图)
        if donut:
            ax.text(0, 0.05, 'Total', ha='center', va='center',
                    fontsize=10, color=_hex_to_mpl(self.colors.text_muted))
            ax.text(0, -0.12, _format_value(total), ha='center', va='center',
                    fontsize=16, fontweight='bold',
                    color=_hex_to_mpl(self.colors.text_on_light))

        if title:
            ax.set_title(title, fontsize=16, fontweight='bold',
                         color=_hex_to_mpl(self.colors.text_on_light),
                         pad=12, loc='left')

        plt.tight_layout()
        return self._save(fig, output_path, dpi)

    # ================================================================
    # Line Chart
    # ================================================================

    def line_chart(self, x_labels, y_series, series_names=None,
                   title="", markers=True, fill=True,
                   figsize=(8, 4.5), dpi=200, output_path=None):
        """
        折线图

        x_labels: x轴标签
        y_series: [[y1,y2,...], [y1,y2,...]] 多条线
        series_names: 各系列名称
        """
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        x = range(len(x_labels))
        n_series = len(y_series)
        palette = self._palette(n_series)
        names = series_names or [f'S{i+1}' for i in range(n_series)]
        text_on_light = _hex_to_mpl(self.colors.text_on_light)

        for i, (ys, name) in enumerate(zip(y_series, names)):
            color = palette[i]
            ax.plot(x, ys, color=color, linewidth=2.5, label=name,
                    marker='o' if markers else None, markersize=5,
                    markerfacecolor='white', markeredgewidth=2,
                    markeredgecolor=color)
            if fill:
                ax.fill_between(x, ys, alpha=0.08, color=color)

        ax.set_xticks(x)
        ax.set_xticklabels(x_labels)
        ax.grid(axis='y', alpha=0.3)

        # 最后一个数据点标注值
        for i, ys in enumerate(y_series):
            last_val = ys[-1]
            ax.annotate(_format_value(last_val),
                        xy=(len(x) - 1, last_val),
                        xytext=(8, 0), textcoords='offset points',
                        fontsize=10, fontweight='bold', color=palette[i],
                        va='center')

        ax.legend(frameon=False, fontsize=10, loc='upper left')

        if title:
            ax.set_title(title, fontsize=16, fontweight='bold',
                         color=text_on_light, pad=12, loc='left')

        plt.tight_layout()
        return self._save(fig, output_path, dpi)

    # ================================================================
    # Area Chart
    # ================================================================

    def area_chart(self, x_labels, y_series, series_names=None,
                   title="", stacked=True,
                   figsize=(8, 4.5), dpi=200, output_path=None):
        """
        面积图

        stacked: True=堆叠面积, False=独立面积
        """
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        x = range(len(x_labels))
        n_series = len(y_series)
        palette = self._palette(n_series)
        names = series_names or [f'S{i+1}' for i in range(n_series)]
        text_on_light = _hex_to_mpl(self.colors.text_on_light)

        if stacked:
            ax.stackplot(x, *y_series, labels=names, colors=palette, alpha=0.75)
        else:
            for i, (ys, name) in enumerate(zip(y_series, names)):
                ax.fill_between(x, ys, alpha=0.25, color=palette[i], label=name)
                ax.plot(x, ys, color=palette[i], linewidth=2)

        ax.set_xticks(x)
        ax.set_xticklabels(x_labels)
        ax.grid(axis='y', alpha=0.3)
        ax.legend(frameon=False, fontsize=10, loc='upper left')

        if title:
            ax.set_title(title, fontsize=16, fontweight='bold',
                         color=text_on_light, pad=12, loc='left')

        plt.tight_layout()
        return self._save(fig, output_path, dpi)

    # ================================================================
    # Funnel Chart (TAM/SAM/SOM)
    # ================================================================

    def funnel_chart(self, labels, values, title="",
                     figsize=(7, 4.5), dpi=200, output_path=None):
        """
        漏斗图 - 适合展示 TAM/SAM/SOM 市场规模
        """
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        n = len(labels)
        max_val = max(values)
        palette = self._palette(n)
        text_on_light = _hex_to_mpl(self.colors.text_on_light)

        for i, (label, val) in enumerate(zip(labels, values)):
            width = val / max_val
            left = (1 - width) / 2
            ax.barh(n - 1 - i, width, left=left, height=0.6,
                    color=palette[i], edgecolor='white', linewidth=1.5)
            ax.text(0.5, n - 1 - i, f'{label}\n{_format_value(val)}',
                    ha='center', va='center', fontsize=12, fontweight='bold',
                    color='white')

        ax.set_xlim(0, 1)
        ax.set_ylim(-0.5, n - 0.3)
        ax.axis('off')

        if title:
            ax.set_title(title, fontsize=16, fontweight='bold',
                         color=text_on_light, pad=12, loc='left')

        plt.tight_layout()
        return self._save(fig, output_path, dpi)
