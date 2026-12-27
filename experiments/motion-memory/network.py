"""Date-held-out lag curve regression for both replay paths."""

import torch
from torch import nn
from torch.nn.functional import normalize


def fit(X, Y, mask, motion):
    torch.manual_seed(218)
    net = nn.Sequential(nn.Linear(X.shape[1], 32), nn.SiLU(), nn.Linear(32, 109))
    x = X[mask].clone()
    if not motion:
        x[:, 112:116] = 0
    opt = torch.optim.AdamW(net.parameters(), lr=0.006)
    for _ in range(45):
        opt.zero_grad()
        y = normalize(x[:, :109] + net(x))
        loss = 1 - (y * Y[mask]).sum(1).mean()
        loss.backward()
        opt.step()
    return net.eval()


@torch.no_grad()
def predict(net, x, motion):
    x = x.clone()
    if not motion:
        x[:, 112:116] = 0
    return normalize(x[:, :109] + net(x))
