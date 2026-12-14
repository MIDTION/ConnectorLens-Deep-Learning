"use client";

import { createContext, useContext, useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";
import { models, samplePath } from "./connector-data";
import type { ModelId, Result, Sample } from "./connector-data";

type Inventory = { id: ModelId; ready: boolean };
type Selection = { file: File; sample?: never } | { sample: Sample; file?: never };
export type Crop = readonly [number, number, number, number];
type Rotation = "0" | "90" | "180" | "270";

export const allowedTypes = ["image/jpeg", "image/png", "image/webp"];
const maxImageBytes = 8 * 1024 * 1024;

function useAnalysisState() {
  const [selection, setSelection] = useState<Selection | null>();
  const [preview, setPreview] = useState<{ file: File; url: string }>();
  const [model, setModel] = useState<ModelId>();
  const [inventory, setInventory] = useState<Inventory[]>();
  const [crop, setCrop] = useState<Crop>();
  const [rotation, setRotation] = useState<Rotation>("0");
  const [result, setResult] = useState<{ data: Result; model: ModelId; crop?: Crop; rotation: Rotation }>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const requestInFlight = useRef(false);
  const selectedModel = models.find((item) => item.id === model)
    ?? models.find((item) => inventory?.some((entry) => entry.id === item.id && entry.ready))
    ?? models[0];
  const modelReady = inventory?.find((item) => item.id === selectedModel.id)?.ready;
  const file = selection?.file;
  const sample = selection?.sample;

  useEffect(() => {
    const controller = new AbortController();
    fetch("/api/models", { signal: controller.signal })
      .then((response) => response.ok ? response.json() : undefined)
      .then((items) => { if (Array.isArray(items)) setInventory(items); })
      .catch(() => {});
    return () => controller.abort();
  }, []);

  useEffect(() => {
    if (!file) return;
    const url = URL.createObjectURL(file);
    setPreview({ file, url });
    return () => URL.revokeObjectURL(url);
  }, [file]);

  function updateSelection(next?: Selection, message = "") {
    if (requestInFlight.current) return;
    setSelection(next ?? null);
    setCrop(undefined);
    setRotation("0");
    setResult(undefined);
    setError(message);
  }

  function chooseFile(candidate?: File) {
    if (!candidate) return;
    if (!allowedTypes.includes(candidate.type)) {
      updateSelection(undefined, "กรุณาเลือกภาพ JPG, PNG หรือ WebP");
    } else if (candidate.size === 0 || candidate.size > maxImageBytes) {
      updateSelection(undefined, "ไฟล์ภาพต้องมีข้อมูลและมีขนาดไม่เกิน 8 MB");
    } else {
      updateSelection({ file: candidate });
    }
  }

  function chooseModel(next: ModelId) {
    if (requestInFlight.current) return;
    setModel(next);
    setResult(undefined);
    setError("");
  }

  function changeCrop(next?: Crop) {
    if (requestInFlight.current) return;
    setCrop(next);
    setRotation("0");
    setResult(undefined);
    setError("");
  }

  function changeRotation(next: Rotation) {
    if (requestInFlight.current) return;
    setRotation(next);
    setResult(undefined);
    setError("");
  }

  async function analyze(fallbackSample?: Sample) {
    const picture = selection ?? (fallbackSample && { sample: fallbackSample });
    if (requestInFlight.current || !picture) return false;
    requestInFlight.current = true;
    setSelection(picture);
    setModel(selectedModel.id);
    setError("");
    setResult(undefined);
    setBusy(true);

    try {
      const data = new FormData();
      if (picture.file) {
        data.set("image", picture.file);
      } else {
        const response = await fetch(samplePath(picture.sample));
        if (!response.ok) throw new Error("เปิดภาพตัวอย่างไม่ได้ กรุณาเลือกภาพใหม่");
        data.set("image", await response.blob(), picture.sample.filename);
      }
      data.set("model", selectedModel.id);
      if (crop) data.set("crop", JSON.stringify(crop));
      if (rotation !== "0") data.set("rotation", rotation);

      const response = await fetch("/api/analyze", { method: "POST", body: data });
      const payload = await response.json();
      if (!response.ok) {
        throw new Error(typeof payload.detail === "string" ? payload.detail : "วิเคราะห์ภาพไม่สำเร็จ");
      }
      setResult({ data: payload, model: selectedModel.id, crop, rotation });
      return true;
    } catch (cause) {
      setError(cause instanceof Error && !(cause instanceof SyntaxError || cause instanceof TypeError)
        ? cause.message : "ติดต่อระบบวิเคราะห์ไม่ได้ กรุณาลองใหม่");
      return false;
    } finally {
      requestInFlight.current = false;
      setBusy(false);
    }
  }

  return {
    selection, sample, filename: file?.name ?? sample?.filename,
    imageUrl: sample ? samplePath(sample) : preview?.file === file ? preview?.url : undefined,
    model: selectedModel, modelReady, result, busy, error, updateSelection, chooseFile, chooseModel, analyze,
    crop, rotation, changeCrop, changeRotation,
  };
}

const AnalysisContext = createContext<ReturnType<typeof useAnalysisState> | null>(null);

export function AnalysisProvider({ children }: { children: ReactNode }) {
  return <AnalysisContext.Provider value={useAnalysisState()}>{children}</AnalysisContext.Provider>;
}

export function useAnalysis() {
  const state = useContext(AnalysisContext);
  if (!state) throw new Error("AnalysisProvider is required");
  return state;
}
