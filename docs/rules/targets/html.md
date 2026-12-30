---
hide:
  - toc
---

# HTML register reference

Explore the register map that regforge generates from the DemoMCU
[CMSIS-SVD](../formats/svd.md) file. The preview starts at `GPIOA`. Select `MODER` to see its bit map,
fields and allowed values. Open the full reference to browse all peripherals.

<a class="md-button md-button--primary" href="minimal.html" target="_blank" rel="noopener">Open full reference ↗</a>
<a class="md-button" href="minimal.svd" download>Download SVD</a>

<iframe title="DemoMCU register reference" src="minimal.html#GPIOA" width="100%" style="height: 68vh; min-height: 360px; border: 1px solid var(--md-default-fg-color--lighter); background: white;"></iframe>

## Navigate the reference

Compare the [HTML link and C macro](../device/peripheral/output-names.md) for the same register.

**Overview** shows the device, processor and peripheral list. Select a
peripheral to see its registers. Select a register to inspect its fields,
or follow a shared address link to another view of the same word.
**All registers** opens the full map for searching with Ctrl+F or Cmd+F.

**System** follows your device's appearance. Choose **Light** or **Dark** to
override it for this page. The reference works without JavaScript and stores
no preferences. Older browsers may show a single continuous page.

Register links use the full path, such as `DMA.CH.CTRL`. If the same path
appears twice, the CLI reports both offsets. The second link ends in `:2`
so each entry opens at its own address. See [naming rules](../device/peripheral/naming.md).

## Read an array

The **Arrays** table lists the template, count, step and members. Look on
**Overview** for peripheral arrays, inside a peripheral for registers and
clusters, and inside a register for fields. Field steps are in bits. Other
steps use the device's address units.

- Open <a href="minimal.html#PWMA" target="_blank" rel="noopener">PWMA</a>
  and follow `DT1` in the `DT%s` row. It is the second copy, eight units
  after `DT0`. Its shared address link leads to `DTR1`, the other view of
  that word. The `DTR%s` row lists both raw views.
- Open <a href="minimal.html#DMA" target="_blank" rel="noopener">DMA</a>.
  The cluster `CH[0…3]` stays together. Its four channels start `0x10`
  units apart. The SVD names channel 0 `RX` and channel 1 `TX`.

See [array rules](../device/peripheral/arrays.md) for how these rows are built
and which problems are reported in the terminal.

## Registers to explore

Each link opens the full reference at the selected register.

| Register | What to look for |
|---|---|
| <a href="minimal.html#GPIOA.MODER" target="_blank" rel="noopener">GPIOA.MODER</a> | The bit map places `MODE0` in bits 1–0 and `MODE1` in bits 3–2. Both fields inherit the register's [write constraint](../device/peripheral/register/side-effects.md#write-constraints). |
| <a href="minimal.html#PWMA.DT0" target="_blank" rel="noopener">PWMA.DT0</a> | `DT0` is the first copy of `DT%s`. It shares its address with `DTR0`. Compare [copies and views](../device/peripheral/arrays.md#copies-and-views). |
| <a href="minimal.html#ADC0.DR_Cal" target="_blank" rel="noopener">ADC0.DR_Cal</a> | The [alternate group](../device/peripheral/alternates.md) `Cal` distinguishes two views originally named `DR`. |
| <a href="minimal.html#DMA.CH.XFER_Mem" target="_blank" rel="noopener">DMA.CH.XFER_Mem</a> | `CH` is a [cluster](../device/peripheral/cluster/clusters.md). Its two transfer views share the word at peripheral offset `0x1C` in the first channel. |
| <a href="minimal.html#WDT1.WDT_RELOAD" target="_blank" rel="noopener">WDT1.WDT_RELOAD</a> | `WDT1` declares `RELOAD` and inherits the [prefix](../device/peripheral/naming.md#register-prefixes-and-suffixes) `WDT_` from `WDT0`. |

## Generate your own reference

```sh
regforge device.svd -o device.html
```

The `.html` extension selects the HTML writer. Open the file directly in a
browser. It works offline, with embedded styles and no scripts. Use the
browser's **Print** command to save the full reference as a PDF, even when
viewing one register. Each peripheral starts on a new page.

The reference shows the declared limits on writes. Validation findings appear
in the terminal, so check the command output even when the HTML file opens.
