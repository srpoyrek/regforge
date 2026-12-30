---
hide:
  - toc
---

# HTML register reference

The DemoMCU preview opens at `GPIOA`. Select `MODER` to inspect its fields,
bit map and write constraints.

<a class="md-button md-button--primary" href="minimal.html" target="_blank" rel="noopener">Open full reference ↗</a>
<a class="md-button" href="minimal.svd" download>Download SVD</a>

<iframe title="DemoMCU register reference" src="minimal.html#GPIOA" width="100%" style="height: 68vh; min-height: 360px; border: 1px solid var(--md-default-fg-color--lighter); background: white;"></iframe>

## Navigate the reference

| Control | Function |
|---|---|
| Overview | Device, processor, peripheral list and peripheral arrays |
| Peripheral | Register offsets, addresses and links |
| Register | Bit map, fields, enumerated values and alternate views |
| All registers | Complete map for browser search |
| System, Light, Dark | Page appearance. System follows the operating system. |

A direct link uses the full hardware path, such as `#DMA.CH.CTRL`. Duplicate
paths receive distinct links. The second `P.R0` uses `#P.R0:2`.

## Read an array

The **Arrays** table lists each template, count, step and members.
Field steps are in bits. Other steps are in address units.

- <a href="minimal.html#PWMA" target="_blank" rel="noopener">PWMA</a> contains `DT0` and `DT1`, eight units apart. `DTR0` shares the address of `DT0`.
- <a href="minimal.html#DMA" target="_blank" rel="noopener">DMA</a> contains four `CH` clusters with a step of `0x10`. Indices 0 and 1 are labeled `RX` and `TX`.

## Registers to explore

| Register | Behavior |
|---|---|
| <a href="minimal.html#GPIOA.MODER" target="_blank" rel="noopener">GPIOA.MODER</a> | The bit map places `MODE0` in bits 1–0 and `MODE1` in bits 3–2. Both fields inherit the register's [write constraint](../device/peripheral/register/side-effects.md#write-constraints). |
| <a href="minimal.html#PWMA.DT0" target="_blank" rel="noopener">PWMA.DT0</a> | `DT0` is the first copy of `DT%s`. It shares its address with `DTR0`. Compare [copies and views](../device/peripheral/arrays.md#copies-and-views). |
| <a href="minimal.html#ADC0.DR_Cal" target="_blank" rel="noopener">ADC0.DR_Cal</a> | The [alternate group](../device/peripheral/alternates.md) `Cal` distinguishes two views originally named `DR`. |
| <a href="minimal.html#DMA.CH.XFER_Mem" target="_blank" rel="noopener">DMA.CH.XFER_Mem</a> | `CH` is a [cluster](../device/peripheral/cluster/clusters.md). Its two transfer views share the word at peripheral offset `0x1C` in the first channel. |
| <a href="minimal.html#WDT1.WDT_RELOAD" target="_blank" rel="noopener">WDT1.WDT_RELOAD</a> | `WDT1` declares `RELOAD` and inherits the [prefix](../device/peripheral/naming.md#register-prefixes-and-suffixes) `WDT_` from `WDT0`. |

## Generate and print

```shell
regforge device.svd -o device.html
```

Open the HTML file directly in a browser. It works offline without JavaScript.
**Print → Save as PDF** includes every peripheral, even from a single register
view. Each peripheral starts on a new page.
