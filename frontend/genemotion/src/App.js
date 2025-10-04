import React, { useRef, useState, useEffect } from "react";

const EmotionToImage = () => {
  const videoRef = useRef(null);
  const [emotion, setEmotion] = useState("");
  const [imageSrc, setImageSrc] = useState("");
  const [loading, setLoading] = useState(false);

  // Start webcam
  useEffect(() => {
    navigator.mediaDevices.getUserMedia({ video: true })
      .then(stream => {
        if (videoRef.current) videoRef.current.srcObject = stream;
      })
      .catch(err => console.error("⚠️ Camera error:", err));
  }, []);

  // Function to speak text
  const speak = (text) => {
    if ('speechSynthesis' in window) {
      const utterance = new SpeechSynthesisUtterance(text);
      window.speechSynthesis.speak(utterance);
    }
  };

  const handleCapture = async () => {
    if (!videoRef.current) return;
    const video = videoRef.current;

    if (!video.videoWidth || !video.videoHeight) {
      alert("⚠️ Camera not ready yet!");
      return;
    }

    setLoading(true);
    setEmotion("");
    setImageSrc("");

    // Speak status
    speak("Detecting emotion and generating image");

    // Capture frame
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0);

    canvas.toBlob(async (blob) => {
      const formData = new FormData();
      formData.append("image", blob, "frame.jpg");

      try {
        const res = await fetch("http://127.0.0.1:5000/detect_emotion", {
          method: "POST",
          body: formData,
        });

        const data = await res.json();
        console.log("✅ Response data:", data);

        if (data.error) {
          setEmotion("⚠️ " + data.error);
          setImageSrc("");
          speak("Failed to detect emotion or generate image");
        } else {
          setEmotion(`😊 Detected Emotion: ${data.emotion}`);
          setImageSrc(data.image); // base64 or URL
          speak(`Detected emotion is ${data.emotion} and image is generated successfully. Check it out! If you want to generate again, click the button below.`);
        }
      } catch (err) {
        console.error("⚠️ Fetch error:", err);
        setEmotion("❌ Failed to connect to server!");
        setImageSrc("");
        speak("Failed to connect to server");
      } finally {
        setLoading(false);
      }
    }, "image/jpeg");
  };

  return (
    <div style={{ textAlign: "center", marginTop: "30px", fontFamily: "Arial, sans-serif" }}>
      <h2>🎭 Real-Time Emotion Detection + AI Image Generator</h2>
      <video
        ref={videoRef}
        autoPlay
        playsInline
        width="320"
        height="240"
        style={{ border: "2px solid #444", borderRadius: "8px", background: "#000" }}
      />
      <br />
      <button
        onClick={handleCapture}
        style={{
          padding: "10px 20px",
          fontSize: "16px",
          marginTop: "20px",
          cursor: "pointer",
          border: "none",
          borderRadius: "5px",
          background: "#007bff",
          color: "white",
        }}
      >
        📸 Capture & Generate Image
      </button>

      <h3 style={{ marginTop: "20px", color: "#222" }}>
        {loading ? "⏳ Detecting emotion and generating image..." : emotion}
      </h3>

      {imageSrc && (
        <img
          src={imageSrc}
          alt="Generated"
          width="320"
          height="240"
          style={{ border: "2px solid #444", borderRadius: "8px", marginTop: "10px" }}
        />
      )}
    </div>
  );
};

export default EmotionToImage;
