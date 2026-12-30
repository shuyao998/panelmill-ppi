# PanelMill · Figure PPI

Will the smallest source panel survive the final print width? This command-line calculator checks raster figures **at their placed width**. It reads pixel dimensions, ignores DPI tags and never rewrites or uploads an image.

## Try a real layout

You have a 160 mm figure, two columns, 4 mm outer margins and a 3 mm gap. Each panel gets 74.5 mm. How many pixels does each source need at 600 DPI?

```sh
python figure_ppi.py --width 160 --cols 2 --margin 4 --gap 3 --dpi 600 --pixels 1800 1800 1800 768
```

```text
Each panel: 74.5000 mm at 600 DPI
OK   Panel 1  1800/1760 px  613.69 PPI  max 76.20 mm
OK   Panel 2  1800/1760 px  613.69 PPI  max 76.20 mm
OK   Panel 3  1800/1760 px  613.69 PPI  max 76.20 mm
LOW  Panel 4  768/1760 px  261.84 PPI  max 32.51 mm
```

Re-export panel 4 from the plotting software at 1,760 px or wider, or place it at 32.51 mm or less. Changing the DPI metadata cannot recover the missing detail.

## Read local files

The numeric example uses only the Python 3 standard library. For image files, install Pillow in your preferred environment. For example, in a virtual environment run

```sh
python -m pip install Pillow
python figure_ppi.py --width 85 --dpi 300 plot.png micrograph.tiff
python figure_ppi.py --width 85 --dpi 300 --csv plot.png micrograph.tiff > preflight.csv
```

Use fresh filenames for CSV redirection. File mode checks single-frame raster dimensions, including EXIF orientation. It does not check a PDF's embedded images, fonts, scale bars, colours, data integrity or any particular journal's requirements. Cropped panels should be measured after cropping.

The required width in pixels is the physical panel width in mm multiplied by the target DPI, divided by 25.4 and rounded up. Effective PPI and maximum width are rounded down to two decimals. The check assumes uniform scaling. A layout application that rounds page, gap and margin pixels separately may differ by a pixel. Exit codes are 0 for all pass, 1 for any low-resolution panel and 2 for an input error. Run tests with `python -B -m unittest`.

## 中文

按印刷宽度批量检查科研图片的有效分辨率。上例中，整图 160 mm，两侧各留 4 mm，中间留 3 mm，分成两列。每张子图宽 74.5 mm，按 600 DPI 至少需要 1,760 像素。第四张图只有 768 像素，请从源图重新导出或缩小排版宽度。输入图像尺寸即可运行，也可安装 Pillow 后读取本地文件。不会上传或改写原图。

## Related software

This repository is the free MIT-licensed command-line checker. PanelMill Offline is a separate desktop-browser tool for assembling labelled panels, saving layout presets and exporting RGB TIFF, PNG and raster PDF. Version 1.0 is offered at US$29 for one user or US$129 for up to ten named lab members. For availability, open an issue labelled “Offline edition inquiry” with the edition you need. Issues are public. Please leave out contact details, payment information and unpublished material. An inquiry is free and creates no order.

