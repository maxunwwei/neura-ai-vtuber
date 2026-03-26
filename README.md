# Neura AI VTuber

一个本地部署的中文 Neuro 风格 AI VTuber 项目。  
A locally deployed Chinese Neuro-style AI VTuber project.

基于 **STT -> LLM -> TTS -> VTube Studio** 的完整链路，实现中文语音对话、人格化回复与表情联动。  
Built around a complete **STT -> LLM -> TTS -> VTube Studio** pipeline for Chinese voice interaction, character-style responses, and expression control.

---

## 项目简介 | Overview

**Neura** 是我开发中的一个本地中文 AI VTuber 项目，目标不是做一个“标准 AI 助手”，而是做出更接近直播互动感的角色型 AI。  
**Neura** is a local Chinese AI VTuber project I am building. The goal is not to make a standard AI assistant, but to create a character-driven AI with a stronger live interaction feel.

当前项目已经基本打通以下核心链路：  
The core pipeline is already working:

- 中文语音输入（STT） / Chinese speech input (STT)
- 本地大语言模型回复（Ollama） / Local LLM responses via Ollama
- 中文语音合成（Coqui / RealtimeTTS） / Chinese TTS output with Coqui / RealtimeTTS
- VTube Studio 表情联动 / VTube Studio expression control
- 基础长期记忆（ChromaDB） / Basic long-term memory with ChromaDB

---

## 角色设定 | Character Direction

- 腹黑 / Slightly sly
- 天真可爱 / Innocent and cute
- 对世界和人类好奇 / Curious about humans and the world
- 有一点孩子气 / Slightly childlike vibe
- 尽量减少通用 AI 助手味 / Less like a generic AI assistant

---

## 核心功能 | Features

- 本地部署 / Local-first deployment
- 中文语音问答 / Chinese voice conversation
- 基于 Ollama 的本地模型回复 / Ollama-based local LLM
- 中文 TTS 输出 / Chinese TTS output
- VTube Studio 热键表情控制 / VTube Studio hotkey-based expression control
- ChromaDB 长期记忆 / Long-term memory with ChromaDB

---

## 技术栈 | Tech Stack

- Python
- Ollama
- Qwen2.5:14B
- gpt-oss:20B
- RealtimeSTT
- RealtimeTTS
- Coqui TTS
- VTube Studio Plugin API
- ChromaDB

---

## 当前状态 | Current Status

当前主链路已经基本跑通：  
The main pipeline is already working:

- STT 可识别中文语音 / STT can recognize Chinese speech
- Prompter 只在收到用户消息时触发 / Prompter only responds to actual user input
- Ollama 可返回正常文本回复 / Ollama can return normal text responses
- TTS 已能输出中文语音 / TTS can already generate Chinese speech
- VTube Studio 已可连接、认证并触发表情 / VTube Studio integration is working
- 表情已支持随说话状态触发与清理 / Expressions can be triggered and cleared with speaking state

当前主要优化方向：  
Current optimization priorities:

- 提高 Ollama 稳定性 / Improve Ollama stability
- 提高中文发声自然度 / Improve Chinese speech naturalness
- 优化表情逻辑 / Improve expression behavior

The long-term goal of this project is not just to build a working voice assistant pipeline, but to create a **local Chinese Neuro-style AI VTuber** that feels alive, expressive, and suitable for real interaction on consumer hardware.

这个项目的长期目标，不只是做一个能跑通语音链路的系统，而是做出一个**本地部署、中文自然、具有人设与直播互动感的 Neuro 风格 AI VTuber**。

Future directions include:

improving runtime stability for longer demo or livestream sessions  
提高整体运行稳定性，支持更长时间的 demo 或直播使用

making Chinese TTS sound more natural, smoother, and less like segmented reading  
继续提升中文 TTS 的自然度、流畅度，减少“一字一句”的播报感

strengthening Neura’s character consistency so the interaction feels more like a VTuber persona than a generic assistant  
强化 Neura 的角色一致性，让互动更像 VTuber 人设而不是通用助手

improving expression selection and timing so voice, emotion, and model behavior feel more unified  
优化表情选择与触发时机，让声音、情绪和模型表现更统一

expanding the project into a more complete portfolio-ready and stream-ready local AI VTuber system  
逐步把项目发展成一个更完整、可用于作品集展示，甚至可用于直播互动的本地 AI VTuber 系统

---

## 项目架构 | Architecture

```text
STT -> Prompter -> Ollama LLM -> TTS -> VTube Studio
