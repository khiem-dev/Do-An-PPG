/* Tu dong sinh boi python/export_sqi_c.py - KHONG SUA TAY */
#ifndef SQI_TREES_H
#define SQI_TREES_H

/* Thu tu dac trung f[0..6]:
 * f[0] = pi_pct
 * f[1] = ppg_std
 * f[2] = ibi_std
 * f[3] = valid_ibi_ratio
 * f[4] = spec_purity
 * f[5] = acc_mean_g
 * f[6] = acc_max_g
 */

static float sqi_tree_0(const float f[7]) {
    if (f[6] <= 0.833020f) {
        if (f[4] <= 0.501809f) {
            if (f[1] <= 293.167206f) {
                if (f[6] <= 0.148809f) {
                    return 0.059829f;
                } else {
                    return 0.533333f;
                }
            } else {
                if (f[0] <= 1.716675f) {
                    return 0.680851f;
                } else {
                    return 0.448276f;
                }
            }
        } else {
            if (f[0] <= 0.317136f) {
                if (f[2] <= 0.104295f) {
                    return 1.000000f;
                } else {
                    return 0.186047f;
                }
            } else {
                if (f[5] <= 0.012473f) {
                    return 0.949749f;
                } else {
                    return 0.659184f;
                }
            }
        }
    } else {
        if (f[1] <= 1315.701721f) {
            if (f[5] <= 0.239283f) {
                if (f[0] <= 1.425364f) {
                    return 0.846154f;
                } else {
                    return 0.370370f;
                }
            } else {
                if (f[0] <= 0.709758f) {
                    return 0.117647f;
                } else {
                    return 0.004878f;
                }
            }
        } else {
            if (f[5] <= 0.166670f) {
                return 1.000000f;
            } else {
                if (f[6] <= 1.170493f) {
                    return 0.200000f;
                } else {
                    return 0.000000f;
                }
            }
        }
    }
}

static float sqi_tree_1(const float f[7]) {
    if (f[5] <= 0.229415f) {
        if (f[5] <= 0.012372f) {
            if (f[3] <= 0.939338f) {
                if (f[2] <= 0.180129f) {
                    return 0.800000f;
                } else {
                    return 0.266667f;
                }
            } else {
                if (f[0] <= 0.209784f) {
                    return 0.000000f;
                } else {
                    return 0.898551f;
                }
            }
        } else {
            if (f[0] <= 0.313043f) {
                if (f[0] <= 0.240127f) {
                    return 0.000000f;
                } else {
                    return 0.277778f;
                }
            } else {
                if (f[4] <= 0.805561f) {
                    return 0.581818f;
                } else {
                    return 0.907407f;
                }
            }
        }
    } else {
        if (f[5] <= 0.279356f) {
            if (f[1] <= 1001.886627f) {
                if (f[3] <= 0.940972f) {
                    return 1.000000f;
                } else {
                    return 0.218750f;
                }
            } else {
                if (f[2] <= 0.176440f) {
                    return 0.000000f;
                } else {
                    return 0.500000f;
                }
            }
        } else {
            return 0.000000f;
        }
    }
}

static float sqi_tree_2(const float f[7]) {
    if (f[4] <= 0.503419f) {
        if (f[4] <= 0.281115f) {
            if (f[2] <= 0.149706f) {
                if (f[3] <= 0.945906f) {
                    return 1.000000f;
                } else {
                    return 0.000000f;
                }
            } else {
                if (f[0] <= 4.384934f) {
                    return 0.000000f;
                } else {
                    return 0.133333f;
                }
            }
        } else {
            if (f[5] <= 0.230934f) {
                if (f[0] <= 0.663733f) {
                    return 0.086614f;
                } else {
                    return 0.630901f;
                }
            } else {
                if (f[2] <= 0.192270f) {
                    return 0.000000f;
                } else {
                    return 0.111111f;
                }
            }
        }
    } else {
        if (f[4] <= 0.792728f) {
            if (f[6] <= 0.894659f) {
                if (f[1] <= 104.064590f) {
                    return 0.000000f;
                } else {
                    return 0.722533f;
                }
            } else {
                if (f[6] <= 1.063700f) {
                    return 0.321429f;
                } else {
                    return 0.008696f;
                }
            }
        } else {
            if (f[0] <= 0.908665f) {
                return 1.000000f;
            } else {
                if (f[4] <= 0.843903f) {
                    return 0.758621f;
                } else {
                    return 0.931818f;
                }
            }
        }
    }
}

static float sqi_tree_3(const float f[7]) {
    if (f[6] <= 0.874894f) {
        if (f[3] <= 0.806250f) {
            if (f[3] <= 0.757353f) {
                return 0.000000f;
            } else {
                if (f[1] <= 484.717270f) {
                    return 0.000000f;
                } else {
                    return 1.000000f;
                }
            }
        } else {
            if (f[0] <= 0.242238f) {
                return 0.000000f;
            } else {
                if (f[0] <= 4.519640f) {
                    return 0.722449f;
                } else {
                    return 0.222222f;
                }
            }
        }
    } else {
        if (f[6] <= 1.139059f) {
            if (f[6] <= 1.037566f) {
                if (f[0] <= 1.359739f) {
                    return 0.185185f;
                } else {
                    return 0.030303f;
                }
            } else {
                if (f[5] <= 0.292358f) {
                    return 1.000000f;
                } else {
                    return 0.000000f;
                }
            }
        } else {
            if (f[4] <= 0.237490f) {
                if (f[1] <= 654.033051f) {
                    return 1.000000f;
                } else {
                    return 0.000000f;
                }
            } else {
                if (f[5] <= 0.077964f) {
                    return 0.800000f;
                } else {
                    return 0.009346f;
                }
            }
        }
    }
}

static float sqi_tree_4(const float f[7]) {
    if (f[6] <= 0.884491f) {
        if (f[1] <= 105.147312f) {
            return 0.000000f;
        } else {
            if (f[1] <= 1792.533386f) {
                if (f[4] <= 0.501337f) {
                    return 0.513699f;
                } else {
                    return 0.752518f;
                }
            } else {
                if (f[3] <= 0.870833f) {
                    return 0.333333f;
                } else {
                    return 0.000000f;
                }
            }
        }
    } else {
        if (f[0] <= 0.454707f) {
            if (f[2] <= 0.162742f) {
                return 1.000000f;
            } else {
                return 0.000000f;
            }
        } else {
            if (f[5] <= 0.241741f) {
                if (f[0] <= 0.887856f) {
                    return 0.000000f;
                } else {
                    return 0.566667f;
                }
            } else {
                if (f[1] <= 542.118774f) {
                    return 0.042857f;
                } else {
                    return 0.000000f;
                }
            }
        }
    }
}

static float sqi_tree_5(const float f[7]) {
    if (f[0] <= 0.235377f) {
        return 0.000000f;
    } else {
        if (f[5] <= 0.242897f) {
            if (f[1] <= 1020.364471f) {
                if (f[0] <= 2.140982f) {
                    return 0.672652f;
                } else {
                    return 0.857143f;
                }
            } else {
                if (f[4] <= 0.407530f) {
                    return 0.151515f;
                } else {
                    return 0.634328f;
                }
            }
        } else {
            if (f[5] <= 0.281135f) {
                if (f[1] <= 583.027222f) {
                    return 0.500000f;
                } else {
                    return 0.055556f;
                }
            } else {
                return 0.000000f;
            }
        }
    }
}

static float sqi_tree_6(const float f[7]) {
    if (f[5] <= 0.242897f) {
        if (f[4] <= 0.480680f) {
            if (f[6] <= 0.098182f) {
                if (f[0] <= 1.358207f) {
                    return 0.050000f;
                } else {
                    return 1.000000f;
                }
            } else {
                if (f[0] <= 0.663733f) {
                    return 0.040000f;
                } else {
                    return 0.613953f;
                }
            }
        } else {
            if (f[0] <= 0.233456f) {
                return 0.000000f;
            } else {
                if (f[6] <= 0.333965f) {
                    return 0.821363f;
                } else {
                    return 0.597458f;
                }
            }
        }
    } else {
        if (f[2] <= 0.189277f) {
            if (f[1] <= 319.327805f) {
                if (f[0] <= 0.685882f) {
                    return 0.000000f;
                } else {
                    return 0.800000f;
                }
            } else {
                return 0.000000f;
            }
        } else {
            if (f[2] <= 0.189827f) {
                return 1.000000f;
            } else {
                if (f[2] <= 0.210346f) {
                    return 0.214286f;
                } else {
                    return 0.000000f;
                }
            }
        }
    }
}

static float sqi_tree_7(const float f[7]) {
    if (f[4] <= 0.655469f) {
        if (f[6] <= 0.829443f) {
            if (f[4] <= 0.412578f) {
                if (f[5] <= 0.056450f) {
                    return 0.097561f;
                } else {
                    return 0.729412f;
                }
            } else {
                if (f[0] <= 0.427503f) {
                    return 0.134146f;
                } else {
                    return 0.678788f;
                }
            }
        } else {
            if (f[3] <= 0.935417f) {
                if (f[5] <= 0.242710f) {
                    return 0.750000f;
                } else {
                    return 0.000000f;
                }
            } else {
                if (f[1] <= 1499.360840f) {
                    return 0.091954f;
                } else {
                    return 0.000000f;
                }
            }
        }
    } else {
        if (f[5] <= 0.245008f) {
            if (f[5] <= 0.012446f) {
                if (f[0] <= 2.397834f) {
                    return 1.000000f;
                } else {
                    return 0.727273f;
                }
            } else {
                if (f[4] <= 0.788034f) {
                    return 0.606965f;
                } else {
                    return 0.876812f;
                }
            }
        } else {
            if (f[1] <= 338.850174f) {
                if (f[5] <= 0.295801f) {
                    return 1.000000f;
                } else {
                    return 0.000000f;
                }
            } else {
                return 0.000000f;
            }
        }
    }
}

static float sqi_tree_8(const float f[7]) {
    if (f[0] <= 0.235184f) {
        return 0.000000f;
    } else {
        if (f[5] <= 0.242925f) {
            if (f[1] <= 1837.734375f) {
                if (f[6] <= 0.680482f) {
                    return 0.734533f;
                } else {
                    return 0.583333f;
                }
            } else {
                if (f[1] <= 2532.399170f) {
                    return 0.222222f;
                } else {
                    return 0.000000f;
                }
            }
        } else {
            if (f[5] <= 0.276933f) {
                if (f[0] <= 2.894905f) {
                    return 0.133333f;
                } else {
                    return 1.000000f;
                }
            } else {
                return 0.000000f;
            }
        }
    }
}

static float sqi_tree_9(const float f[7]) {
    if (f[4] <= 0.548218f) {
        if (f[4] <= 0.412480f) {
            if (f[0] <= 0.623667f) {
                if (f[0] <= 0.565632f) {
                    return 0.000000f;
                } else {
                    return 0.166667f;
                }
            } else {
                if (f[4] <= 0.162634f) {
                    return 1.000000f;
                } else {
                    return 0.317972f;
                }
            }
        } else {
            if (f[4] <= 0.413516f) {
                return 1.000000f;
            } else {
                if (f[5] <= 0.234154f) {
                    return 0.567010f;
                } else {
                    return 0.022727f;
                }
            }
        }
    } else {
        if (f[6] <= 0.881298f) {
            if (f[4] <= 0.788802f) {
                if (f[6] <= 0.043733f) {
                    return 0.903226f;
                } else {
                    return 0.614815f;
                }
            } else {
                if (f[6] <= 0.332651f) {
                    return 0.952055f;
                } else {
                    return 0.578947f;
                }
            }
        } else {
            if (f[1] <= 220.795380f) {
                return 1.000000f;
            } else {
                if (f[5] <= 0.280315f) {
                    return 0.250000f;
                } else {
                    return 0.000000f;
                }
            }
        }
    }
}

static float sqi_tree_10(const float f[7]) {
    if (f[0] <= 0.238173f) {
        if (f[5] <= 0.011657f) {
            if (f[6] <= 0.059307f) {
                return 0.000000f;
            } else {
                if (f[6] <= 0.079610f) {
                    return 1.000000f;
                } else {
                    return 0.000000f;
                }
            }
        } else {
            return 0.000000f;
        }
    } else {
        if (f[6] <= 0.662824f) {
            if (f[5] <= 0.012557f) {
                if (f[0] <= 2.407950f) {
                    return 0.937173f;
                } else {
                    return 0.736842f;
                }
            } else {
                if (f[6] <= 0.146103f) {
                    return 0.523256f;
                } else {
                    return 0.704062f;
                }
            }
        } else {
            if (f[6] <= 1.184197f) {
                if (f[5] <= 0.276933f) {
                    return 0.422414f;
                } else {
                    return 0.000000f;
                }
            } else {
                if (f[2] <= 0.163072f) {
                    return 0.054945f;
                } else {
                    return 0.000000f;
                }
            }
        }
    }
}

static float sqi_tree_11(const float f[7]) {
    if (f[4] <= 0.651430f) {
        if (f[5] <= 0.253217f) {
            if (f[4] <= 0.408123f) {
                if (f[6] <= 0.158555f) {
                    return 0.054795f;
                } else {
                    return 0.526316f;
                }
            } else {
                if (f[5] <= 0.015873f) {
                    return 0.875000f;
                } else {
                    return 0.479651f;
                }
            }
        } else {
            if (f[0] <= 3.115386f) {
                if (f[0] <= 1.302078f) {
                    return 0.023256f;
                } else {
                    return 0.000000f;
                }
            } else {
                if (f[0] <= 3.240993f) {
                    return 1.000000f;
                } else {
                    return 0.000000f;
                }
            }
        }
    } else {
        if (f[6] <= 0.876108f) {
            if (f[6] <= 0.343967f) {
                if (f[5] <= 0.012446f) {
                    return 0.991935f;
                } else {
                    return 0.796226f;
                }
            } else {
                if (f[2] <= 0.094392f) {
                    return 0.190476f;
                } else {
                    return 0.630435f;
                }
            }
        } else {
            if (f[5] <= 0.158284f) {
                if (f[6] <= 1.220780f) {
                    return 1.000000f;
                } else {
                    return 0.000000f;
                }
            } else {
                if (f[0] <= 0.811533f) {
                    return 0.200000f;
                } else {
                    return 0.000000f;
                }
            }
        }
    }
}

static float sqi_tree_12(const float f[7]) {
    if (f[6] <= 0.837365f) {
        if (f[0] <= 0.235377f) {
            return 0.000000f;
        } else {
            if (f[0] <= 1.295826f) {
                if (f[3] <= 0.878676f) {
                    return 0.150000f;
                } else {
                    return 0.771739f;
                }
            } else {
                if (f[5] <= 0.012848f) {
                    return 0.873786f;
                } else {
                    return 0.556604f;
                }
            }
        }
    } else {
        if (f[6] <= 1.185134f) {
            if (f[6] <= 1.013444f) {
                if (f[2] <= 0.187388f) {
                    return 0.106383f;
                } else {
                    return 0.333333f;
                }
            } else {
                if (f[0] <= 1.547454f) {
                    return 0.909091f;
                } else {
                    return 0.304348f;
                }
            }
        } else {
            if (f[6] <= 1.615945f) {
                if (f[0] <= 1.506870f) {
                    return 0.357143f;
                } else {
                    return 0.000000f;
                }
            } else {
                return 0.000000f;
            }
        }
    }
}

static float sqi_tree_13(const float f[7]) {
    if (f[4] <= 0.697074f) {
        if (f[6] <= 0.894469f) {
            if (f[5] <= 0.056450f) {
                if (f[4] <= 0.424382f) {
                    return 0.154930f;
                } else {
                    return 0.582143f;
                }
            } else {
                if (f[4] <= 0.291357f) {
                    return 0.266667f;
                } else {
                    return 0.707547f;
                }
            }
        } else {
            if (f[6] <= 1.184343f) {
                if (f[3] <= 0.975000f) {
                    return 0.526316f;
                } else {
                    return 0.185714f;
                }
            } else {
                if (f[1] <= 670.259918f) {
                    return 0.083333f;
                } else {
                    return 0.000000f;
                }
            }
        }
    } else {
        if (f[1] <= 251.284790f) {
            if (f[0] <= 0.355465f) {
                if (f[1] <= 165.935478f) {
                    return 0.777778f;
                } else {
                    return 0.000000f;
                }
            } else {
                if (f[6] <= 0.348413f) {
                    return 1.000000f;
                } else {
                    return 0.750000f;
                }
            }
        } else {
            if (f[5] <= 0.156941f) {
                if (f[5] <= 0.008615f) {
                    return 1.000000f;
                } else {
                    return 0.745247f;
                }
            } else {
                if (f[2] <= 0.159699f) {
                    return 0.090909f;
                } else {
                    return 0.000000f;
                }
            }
        }
    }
}

static float sqi_tree_14(const float f[7]) {
    if (f[5] <= 0.241741f) {
        if (f[3] <= 0.851648f) {
            if (f[6] <= 0.402569f) {
                return 0.000000f;
            } else {
                if (f[6] <= 0.944096f) {
                    return 1.000000f;
                } else {
                    return 0.000000f;
                }
            }
        } else {
            if (f[5] <= 0.011225f) {
                if (f[2] <= 0.152746f) {
                    return 0.925620f;
                } else {
                    return 0.725000f;
                }
            } else {
                if (f[0] <= 0.238173f) {
                    return 0.000000f;
                } else {
                    return 0.692677f;
                }
            }
        }
    } else {
        if (f[1] <= 1177.266418f) {
            if (f[5] <= 0.253035f) {
                if (f[1] <= 484.387070f) {
                    return 0.750000f;
                } else {
                    return 0.000000f;
                }
            } else {
                if (f[6] <= 1.066901f) {
                    return 0.024390f;
                } else {
                    return 0.000000f;
                }
            }
        } else {
            if (f[5] <= 0.286442f) {
                if (f[0] <= 4.339546f) {
                    return 1.000000f;
                } else {
                    return 0.000000f;
                }
            } else {
                return 0.000000f;
            }
        }
    }
}

static inline int sqi_rf_predict(const float f[7], float *prob_good_out)
{
    float sum = 0.0f;
    sum += sqi_tree_0(f);
    sum += sqi_tree_1(f);
    sum += sqi_tree_2(f);
    sum += sqi_tree_3(f);
    sum += sqi_tree_4(f);
    sum += sqi_tree_5(f);
    sum += sqi_tree_6(f);
    sum += sqi_tree_7(f);
    sum += sqi_tree_8(f);
    sum += sqi_tree_9(f);
    sum += sqi_tree_10(f);
    sum += sqi_tree_11(f);
    sum += sqi_tree_12(f);
    sum += sqi_tree_13(f);
    sum += sqi_tree_14(f);
    float p = sum * 0.06666667f;
    if (prob_good_out) *prob_good_out = p;
    return (p >= 0.5f) ? 1 : 0;
}

#endif /* SQI_TREES_H */
