"""The required baseline (small CNN from scratch), the fine-tuned ConvNeXt models (Tiny, Small), and the
experiment backbones of 2026-10-24 (`Net`): ConvNeXt-Small with auxiliary heads, ConvNeXt-Small with
ImageNet-22k weights (timm, D8) and BioCLIP 2 (open_clip, D7).

Every model has `.norm` = (mean, std) of its pretraining, used by `data.to_device`."""
from __future__ import annotations

import torch
from torch import nn


class BaselineCNN(nn.Module):
    """4 conv blocks (32→256 channels), global average pooling, dropout, linear. About 1.2M parameters."""

    def __init__(self, n_classes: int):
        super().__init__()
        layers, c_in = [], 3
        for c in (32, 64, 128, 256):
            layers += [nn.Conv2d(c_in, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU(inplace=True),
                       nn.Conv2d(c, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU(inplace=True),
                       nn.MaxPool2d(2)]
            c_in = c
        self.features = nn.Sequential(*layers)
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(0.3), nn.Linear(256, n_classes))

    def forward(self, x):
        return self.head(self.features(x))


IMAGENET = ((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))
CLIP = ((0.48145466, 0.4578275, 0.40821073), (0.26862954, 0.26130258, 0.27577711))


class Net(nn.Module):
    """Backbone → pooled features → main head (+ optional auxiliary heads, used only in training).

    forward() returns the main logits, so evaluation and inference are unchanged; forward_all() also returns
    the auxiliary logits (e.g. species, look-alike group)."""

    def __init__(self, backbone: nn.Module, dim: int, n_classes: int, aux: dict | None = None,
                 norm=IMAGENET, frozen: bool = False):
        super().__init__()
        self.backbone, self.norm, self.frozen = backbone, norm, frozen
        self.head = nn.Linear(dim, n_classes)
        self.aux = nn.ModuleDict({k: nn.Linear(dim, n) for k, n in (aux or {}).items()})
        if frozen:
            for p in self.backbone.parameters():
                p.requires_grad_(False)

    def features(self, x):
        return self.backbone(x)

    def forward(self, x):
        return self.head(self.features(x))

    def forward_all(self, x):
        f = self.features(x)
        return self.head(f), {k: h(f) for k, h in self.aux.items()}


class _TvConvNeXtFeatures(nn.Module):
    def __init__(self, m):
        super().__init__()
        self.features, self.avgpool, self.norm = m.features, m.avgpool, m.classifier[:2]   # LayerNorm2d + Flatten

    def forward(self, x):
        return self.norm(self.avgpool(self.features(x)))


class _ClipVisual(nn.Module):
    def __init__(self, visual):
        super().__init__()
        self.visual = visual

    def forward(self, x):
        return self.visual(x)


def build(name: str, n_classes: int, pretrained: bool = True, aux: dict | None = None,
          frozen: bool = False) -> nn.Module:
    """aux = {head name: n classes} for multi-target training; frozen = linear probe (backbone not trained)."""
    if name == "baseline":
        m = BaselineCNN(n_classes)
        m.norm = IMAGENET
        return m
    if name == "convnext_small_mt":                          # torchvision ConvNeXt-Small (IN-1k) + aux heads
        from torchvision import models as tvm
        tv = tvm.convnext_small(weights=tvm.ConvNeXt_Small_Weights.IMAGENET1K_V1 if pretrained else None,
                                stochastic_depth_prob=0.2)
        return Net(_TvConvNeXtFeatures(tv), tv.classifier[2].in_features, n_classes, aux, IMAGENET, frozen)
    if name == "convnext_small_22k":                         # timm, ImageNet-22k pretrained, fine-tuned on 1k at 384
        import timm
        bb = timm.create_model("convnext_small.fb_in22k_ft_in1k_384", pretrained=pretrained, num_classes=0,
                               drop_path_rate=0.2)
        cfg = bb.pretrained_cfg
        return Net(bb, bb.num_features, n_classes, aux, (tuple(cfg["mean"]), tuple(cfg["std"])), frozen)
    if name == "bioclip2":                                   # open_clip ViT-L/14, TreeOfLife-200M
        import open_clip
        # The hub config always loads the pretrained weights (cached locally); a saved run's state dict then
        # replaces them.
        visual = open_clip.create_model("hf-hub:imageomics/bioclip-2").visual
        return Net(_ClipVisual(visual), visual.output_dim, n_classes, aux, CLIP, frozen)
    if name in ("convnext", "convnext_small"):
        from torchvision import models as tvm
        if name == "convnext":
            m = tvm.convnext_tiny(weights=tvm.ConvNeXt_Tiny_Weights.IMAGENET1K_V1 if pretrained else None,
                                  stochastic_depth_prob=0.1)
        else:
            m = tvm.convnext_small(weights=tvm.ConvNeXt_Small_Weights.IMAGENET1K_V1 if pretrained else None,
                                   stochastic_depth_prob=0.2)
        m.classifier[2] = nn.Linear(m.classifier[2].in_features, n_classes)
        m.norm = IMAGENET
        return m
    raise ValueError(name)


def head_parameters(model: nn.Module, name: str):
    """(head, rest) parameter lists: the new head learns faster than the pretrained backbone."""
    if isinstance(model, Net):
        head = list(model.head.parameters()) + list(model.aux.parameters())
    else:
        head = list(model.classifier[2].parameters()) if name.startswith("convnext") else list(model.head.parameters())
    ids = {id(p) for p in head}
    return head, [p for p in model.parameters() if id(p) not in ids]


def pick_device(gpu: int | None = None) -> torch.device:
    if not torch.cuda.is_available():
        return torch.device("cpu")
    if gpu is None:
        gpu = max(range(torch.cuda.device_count()), key=lambda i: torch.cuda.mem_get_info(i)[0])
    return torch.device(f"cuda:{gpu}")
