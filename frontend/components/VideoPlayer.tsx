export default function VideoPlayer({ src }: { src: string }) {
  return (
    <div className="mt-8">
      <video
        controls
        className="w-full rounded-2xl glow"
        src={src}
      />
      <button className="mt-4 px-6 py-3 bg-purple-600 rounded-xl hover:bg-purple-700 transition">
        Download Highlight
      </button>
    </div>
  );
}