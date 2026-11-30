# Loss and val metric for the models that predict on the 32x16 grid.
# Kept here so every grid model trains and picks its best epoch the same way.
import numpy as np
from sklearn.metrics import roc_auc_score
import torch
import torch.nn as nn

CELL_SIZE = 16


def grid_loss(obj_logits, box_out, objectness, distances, pos_weight, box_loss_weight):
    # obj_logits: (batch, 32, 16) float
    # box_out:    (batch, 32, 16, 4) float, read as log(distance / CELL_SIZE)
    # objectness: (batch, 32, 16) long, values in {-1, 0, 1}
    # distances:  (batch, 32, 16, 4) float, pixels
    valid = objectness != -1                # cells counted in the objectness loss
    positive = objectness == 1              # cells counted in the box loss

    # Objectness: weighted BCE, averaged over valid cells only
    pos_weight = torch.tensor(pos_weight, device=obj_logits.device)
    bce = nn.functional.binary_cross_entropy_with_logits(
        obj_logits,
        positive.float(),
        reduction='none',
        pos_weight=pos_weight,
    )
    objectness_loss = (bce * valid).sum() / valid.sum().clamp(min=1)

    # Box loss: L1 in log(distance / 16) space, positive cells only
    if positive.any():
        target = torch.log(distances.clamp(min=1.0) / CELL_SIZE)
        box_loss = nn.functional.l1_loss(box_out[positive], target[positive])
    else:
        box_loss = torch.zeros((), device=obj_logits.device)

    loss = objectness_loss + box_loss_weight * box_loss
    return loss, objectness_loss.detach(), box_loss.detach()


def val_cell_auc(scores, objectness):
    # ROC AUC over all cells with objectness != -1
    valid = objectness != -1
    y_true = (objectness[valid] == 1).astype(np.int64)
    y_score = scores[valid]
    if y_true.min() == y_true.max():
        return float('nan')
    return float(roc_auc_score(y_true, y_score))
