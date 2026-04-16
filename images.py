"""
世界上最好的PPT排版引擎 - 图片处理
占位图生成、裁剪适配、圆角处理。
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
from io import BytesIO
from pathlib import Path

from design_system import lighten, darken


def _hex_to_pil(hex_color: str):
    """hex转PIL RGBA元组"""
    h = hex_color.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# ============================================================
# Image Processor
# ============================================================

class ImageProcessor:
    """
    图片处理工具

    用法:
        # 生成占位图
        ImageProcessor.placeholder(800, 600, text="Product", output_path="ph.png")

        # 裁剪适配
        ImageProcessor.fit_crop("photo.jpg", 800, 600, output_path="fit.png")

        # 圆角处理
        ImageProcessor.rounded_corners("photo.jpg", radius=20, output_path="rounded.png")
    """

    @staticmethod
    def placeholder(width: int, height: int, text: str = "",
                     bg_color: str = "#1B2A4A",
                     text_color: str = "#FFFFFF",
                     gradient: bool = True,
                     output_path: str = None):
        """
        生成专业占位图

        - 渐变背景
        - 居中文字
        - 装饰网格线
        """
        img = Image.new('RGBA', (width, height))
        draw = ImageDraw.Draw(img)

        # 渐变背景
        if gradient:
            r1, g1, b1, _ = _hex_to_pil(bg_color)
            r2, g2, b2, _ = _hex_to_pil(darken(bg_color, 0.3))
            for y in range(height):
                t = y / height
                r = int(r1 + (r2 - r1) * t)
                g = int(g1 + (g2 - g1) * t)
                b = int(b1 + (b2 - b1) * t)
                draw.line([(0, y), (width, y)], fill=(r, g, b, 255))
        else:
            img.paste(_hex_to_pil(bg_color), [0, 0, width, height])

        # 装饰网格（微妙）
        grid_color = (255, 255, 255, 15)
        step = max(width, height) // 8
        for x in range(0, width, step):
            draw.line([(x, 0), (x, height)], fill=grid_color, width=1)
        for y in range(0, height, step):
            draw.line([(0, y), (width, y)], fill=grid_color, width=1)

        # 中心装饰框
        margin = min(width, height) // 6
        box_color = (255, 255, 255, 30)
        draw.rounded_rectangle(
            [margin, margin, width - margin, height - margin],
            radius=min(width, height) // 20,
            outline=box_color, width=2
        )

        # 文字
        if text:
            font_size = min(width, height) // 8
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
                font_small = ImageFont.truetype("arial.ttf", font_size // 2)
            except Exception:
                font = ImageFont.load_default()
                font_small = font

            tc = _hex_to_pil(text_color)
            # 主文字
            bbox = draw.textbbox((0, 0), text, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            tx = (width - tw) // 2
            ty = (height - th) // 2
            draw.text((tx, ty), text, fill=tc, font=font)

            # 尺寸标注
            size_text = f"{width} x {height}"
            bbox2 = draw.textbbox((0, 0), size_text, font=font_small)
            tw2 = bbox2[2] - bbox2[0]
            draw.text(((width - tw2) // 2, ty + th + 15), size_text,
                      fill=(255, 255, 255, 120), font=font_small)

        if output_path:
            img.save(output_path)
            return output_path
        buf = BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        return buf

    @staticmethod
    def fit_crop(input_path, container_w: int, container_h: int,
                 mode: str = 'cover', output_path: str = None):
        """
        裁剪适配图片到指定容器

        mode: 'cover' 填满裁剪 | 'contain' 完整显示留白
        """
        img = Image.open(input_path).convert('RGBA')
        img_w, img_h = img.size

        if mode == 'cover':
            scale = max(container_w / img_w, container_h / img_h)
        else:
            scale = min(container_w / img_w, container_h / img_h)

        new_w = int(img_w * scale)
        new_h = int(img_h * scale)
        img = img.resize((new_w, new_h), Image.LANCZOS)

        if mode == 'cover':
            left = (new_w - container_w) // 2
            top = (new_h - container_h) // 2
            img = img.crop((left, top, left + container_w, top + container_h))
        else:
            canvas = Image.new('RGBA', (container_w, container_h), (0, 0, 0, 0))
            paste_x = (container_w - new_w) // 2
            paste_y = (container_h - new_h) // 2
            canvas.paste(img, (paste_x, paste_y))
            img = canvas

        if output_path:
            img.save(output_path)
            return output_path
        buf = BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        return buf

    @staticmethod
    def rounded_corners(input_path, radius: int = 20,
                        output_path: str = None):
        """为图片添加圆角"""
        img = Image.open(input_path).convert('RGBA')
        w, h = img.size

        mask = Image.new('L', (w, h), 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle([(0, 0), (w - 1, h - 1)],
                               radius=radius, fill=255)

        output = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        output.paste(img, (0, 0))
        output.putalpha(mask)

        if output_path:
            output.save(output_path)
            return output_path
        buf = BytesIO()
        output.save(buf, format='PNG')
        buf.seek(0)
        return buf

    @staticmethod
    def overlay_gradient(input_path, direction: str = 'bottom',
                         color: str = '#000000', alpha: int = 128,
                         output_path: str = None):
        """
        为图片添加渐变遮罩（用于图片上叠加文字）

        direction: 'bottom' | 'top' | 'all'
        """
        img = Image.open(input_path).convert('RGBA')
        w, h = img.size

        overlay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        r, g, b, _ = _hex_to_pil(color)

        if direction == 'bottom':
            for y in range(h):
                t = (y / h) ** 2
                a = int(alpha * t)
                draw.line([(0, y), (w, y)], fill=(r, g, b, a))
        elif direction == 'top':
            for y in range(h):
                t = (1 - y / h) ** 2
                a = int(alpha * t)
                draw.line([(0, y), (w, y)], fill=(r, g, b, a))
        else:
            overlay.paste((r, g, b, alpha), [0, 0, w, h])

        result = Image.alpha_composite(img, overlay)

        if output_path:
            result.save(output_path)
            return output_path
        buf = BytesIO()
        result.save(buf, format='PNG')
        buf.seek(0)
        return buf
