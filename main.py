"""
Image Censor Tool - Simple Blur Application
Version: 1.0.0
Created: 2026-01-22

Ứng dụng desktop đơn giản để làm mờ các vùng trên ảnh.
Giữ nguyên chất lượng và phân giải ảnh gốc.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk, ImageFilter
import os
from datetime import datetime
from copy import deepcopy


class ImageCensorApp:
    """Main application class for Image Censor Tool."""
    
    # Constants
    MAX_DISPLAY_WIDTH = 1200
    MAX_DISPLAY_HEIGHT = 700
    MAX_HISTORY_STATES = 10
    DEFAULT_BLUR_RADIUS = 30
    MIN_BLUR_RADIUS = 0
    MAX_BLUR_RADIUS = 100
    
    # Zoom settings
    MIN_ZOOM = 0.25
    MAX_ZOOM = 4.0
    ZOOM_STEP = 0.25
    
    # Drawing modes
    MODE_RECTANGLE = "rectangle"
    MODE_FREEHAND = "freehand"
    
    def __init__(self, root):
        """Initialize the application."""
        self.root = root
        self.root.title("Image Censor Tool")
        self.root.geometry("1280x800")
        self.root.minsize(800, 600)
        
        # Image states
        self.original_image = None      # Original loaded image (never modified)
        self.working_image = None       # Current working image (full resolution)
        self.display_image = None       # Scaled image for display
        self.photo_image = None         # Tkinter PhotoImage for canvas
        
        # Scale factor for coordinate conversion
        self.scale_factor = 1.0
        
        # Zoom level (1.0 = 100%)
        self.zoom_level = 1.0
        self.base_scale = 1.0  # Scale to fit canvas before zoom
        
        # History for undo
        self.history = []
        
        # Selection state
        self.selection_start = None
        self.selection_rect = None
        
        # Drawing mode
        self.drawing_mode = self.MODE_RECTANGLE
        
        # Freehand drawing state
        self.freehand_points = []  # List of (x, y) points for freehand
        self.freehand_lines = []   # Canvas line IDs for preview
        
        # Output directory
        self.output_dir = ""
        self.current_file_path = ""
        
        # Build UI
        self._create_toolbar()
        self._create_canvas()
        self._bind_events()
    
    def _create_toolbar(self):
        """Create the toolbar with controls."""
        toolbar = ttk.Frame(self.root, padding="5")
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        # Open Image button
        self.btn_open = ttk.Button(toolbar, text="📂 Open Image", command=self._open_image)
        self.btn_open.pack(side=tk.LEFT, padx=5)
        
        # Output folder
        self.btn_output = ttk.Button(toolbar, text="📁 Output Folder", command=self._select_output_folder)
        self.btn_output.pack(side=tk.LEFT, padx=5)
        
        self.lbl_output = ttk.Label(toolbar, text="No folder selected", foreground="gray")
        self.lbl_output.pack(side=tk.LEFT, padx=5)
        
        # Separator
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # Blur intensity slider
        ttk.Label(toolbar, text="Blur Intensity:").pack(side=tk.LEFT, padx=5)
        
        self.blur_var = tk.IntVar(value=self.DEFAULT_BLUR_RADIUS)
        self.slider_blur = ttk.Scale(
            toolbar, 
            from_=self.MIN_BLUR_RADIUS, 
            to=self.MAX_BLUR_RADIUS,
            orient=tk.HORIZONTAL,
            variable=self.blur_var,
            length=150,
            command=self._on_slider_change
        )
        self.slider_blur.pack(side=tk.LEFT, padx=5)
        
        # Blur value entry (click to type)
        self.blur_entry_var = tk.StringVar(value=str(self.DEFAULT_BLUR_RADIUS))
        self.entry_blur = ttk.Entry(toolbar, textvariable=self.blur_entry_var, width=5, justify=tk.CENTER)
        self.entry_blur.pack(side=tk.LEFT, padx=2)
        self.entry_blur.bind("<Return>", self._on_blur_entry_change)
        self.entry_blur.bind("<FocusOut>", self._on_blur_entry_change)
        
        # Separator
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # Undo button
        self.btn_undo = ttk.Button(toolbar, text="↩️ Undo", command=self._undo, state=tk.DISABLED)
        self.btn_undo.pack(side=tk.LEFT, padx=5)
        
        # Save button
        self.btn_save = ttk.Button(toolbar, text="💾 Save", command=self._save_image, state=tk.DISABLED)
        self.btn_save.pack(side=tk.LEFT, padx=5)
        
        # Separator
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # Drawing mode toggle
        ttk.Label(toolbar, text="Mode:").pack(side=tk.LEFT, padx=5)
        
        self.mode_var = tk.StringVar(value=self.MODE_RECTANGLE)
        self.btn_rect_mode = ttk.Radiobutton(
            toolbar, 
            text="⬜ Rectangle", 
            variable=self.mode_var, 
            value=self.MODE_RECTANGLE,
            command=self._on_mode_change
        )
        self.btn_rect_mode.pack(side=tk.LEFT, padx=2)
        
        self.btn_freehand_mode = ttk.Radiobutton(
            toolbar, 
            text="✏️ Freehand", 
            variable=self.mode_var, 
            value=self.MODE_FREEHAND,
            command=self._on_mode_change
        )
        self.btn_freehand_mode.pack(side=tk.LEFT, padx=2)
        
        # Separator
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # Zoom controls
        ttk.Label(toolbar, text="Zoom:").pack(side=tk.LEFT, padx=5)
        
        self.btn_zoom_out = ttk.Button(toolbar, text="➖", width=3, command=self._zoom_out)
        self.btn_zoom_out.pack(side=tk.LEFT, padx=2)
        
        self.zoom_var = tk.StringVar(value="100%")
        self.lbl_zoom = ttk.Label(toolbar, textvariable=self.zoom_var, width=6)
        self.lbl_zoom.pack(side=tk.LEFT)
        
        self.btn_zoom_in = ttk.Button(toolbar, text="➕", width=3, command=self._zoom_in)
        self.btn_zoom_in.pack(side=tk.LEFT, padx=2)
        
        self.btn_zoom_fit = ttk.Button(toolbar, text="Fit", width=4, command=self._zoom_fit)
        self.btn_zoom_fit.pack(side=tk.LEFT, padx=2)
        
        # Status label (right side)
        self.lbl_status = ttk.Label(toolbar, text="Ready - Mode: Rectangle", foreground="green")
        self.lbl_status.pack(side=tk.RIGHT, padx=10)
    
    def _create_canvas(self):
        """Create the main canvas for image display with scrollbars."""
        # Frame for canvas with scrollbars
        canvas_frame = ttk.Frame(self.root)
        canvas_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Scrollbars
        self.h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        self.v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        
        # Canvas with scrollbars
        self.canvas = tk.Canvas(
            canvas_frame, 
            bg="#2b2b2b",
            cursor="cross",
            highlightthickness=0,
            xscrollcommand=self.h_scrollbar.set,
            yscrollcommand=self.v_scrollbar.set
        )
        
        # Configure scrollbars
        self.h_scrollbar.config(command=self.canvas.xview)
        self.v_scrollbar.config(command=self.canvas.yview)
        
        # Grid layout for scrollbars
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.v_scrollbar.grid(row=0, column=1, sticky="ns")
        self.h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        canvas_frame.grid_rowconfigure(0, weight=1)
        canvas_frame.grid_columnconfigure(0, weight=1)
        
        # Placeholder text
        self.placeholder_text = self.canvas.create_text(
            0, 0,
            text="Click 'Open Image' to load an image\nThen draw rectangles to blur areas\n\nUse mouse wheel or ➕/➖ to zoom",
            fill="#666666",
            font=("Segoe UI", 14),
            justify=tk.CENTER
        )
        
        # Bind resize to reposition placeholder
        self.canvas.bind("<Configure>", self._on_canvas_resize)
    
    def _bind_events(self):
        """Bind mouse events for selection and zoom."""
        self.canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        self.canvas.bind("<B1-Motion>", self._on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_mouse_up)
        
        # Mouse wheel zoom
        self.canvas.bind("<MouseWheel>", self._on_mouse_wheel)  # Windows
        self.canvas.bind("<Button-4>", self._on_mouse_wheel)    # Linux scroll up
        self.canvas.bind("<Button-5>", self._on_mouse_wheel)    # Linux scroll down
        
        # Keyboard shortcuts
        self.root.bind("<Control-o>", lambda e: self._open_image())
        self.root.bind("<Control-O>", lambda e: self._open_image())
        self.root.bind("<Control-z>", lambda e: self._undo())
        self.root.bind("<Control-Z>", lambda e: self._undo())
        self.root.bind("<Control-s>", lambda e: self._save_image())
        self.root.bind("<Control-S>", lambda e: self._save_image())
    
    def _on_canvas_resize(self, event):
        """Handle canvas resize."""
        # Reposition placeholder text
        self.canvas.coords(self.placeholder_text, event.width // 2, event.height // 2)
        
        # Redraw image if loaded
        if self.working_image:
            self._update_display()
    
    def _on_slider_change(self, value):
        """Handle blur slider change - sync with entry."""
        int_value = int(float(value))
        self.blur_entry_var.set(str(int_value))
    
    def _on_blur_entry_change(self, event=None):
        """Handle blur entry input - sync with slider."""
        try:
            value = int(self.blur_entry_var.get())
            # Clamp to valid range
            value = max(self.MIN_BLUR_RADIUS, min(value, self.MAX_BLUR_RADIUS))
            self.blur_var.set(value)
            self.blur_entry_var.set(str(value))
        except ValueError:
            # Reset to current slider value if invalid input
            self.blur_entry_var.set(str(self.blur_var.get()))
    
    def _on_mode_change(self):
        """Handle drawing mode change."""
        self.drawing_mode = self.mode_var.get()
        mode_name = "Rectangle" if self.drawing_mode == self.MODE_RECTANGLE else "Freehand"
        self.lbl_status.config(text=f"Mode: {mode_name}", foreground="green")
    
    def _zoom_in(self):
        """Zoom in the image."""
        if self.working_image and self.zoom_level < self.MAX_ZOOM:
            self.zoom_level = min(self.zoom_level + self.ZOOM_STEP, self.MAX_ZOOM)
            self._update_display()
            self._update_zoom_label()
    
    def _zoom_out(self):
        """Zoom out the image."""
        if self.working_image and self.zoom_level > self.MIN_ZOOM:
            self.zoom_level = max(self.zoom_level - self.ZOOM_STEP, self.MIN_ZOOM)
            self._update_display()
            self._update_zoom_label()
    
    def _zoom_fit(self):
        """Reset zoom to fit canvas."""
        if self.working_image:
            self.zoom_level = 1.0
            self._update_display()
            self._update_zoom_label()
    
    def _update_zoom_label(self):
        """Update the zoom percentage label."""
        actual_zoom = self.base_scale * self.zoom_level * 100
        self.zoom_var.set(f"{int(actual_zoom)}%")
    
    def _on_mouse_wheel(self, event):
        """Handle mouse wheel for zooming."""
        if not self.working_image:
            return
        
        # Determine scroll direction
        if event.num == 5 or event.delta < 0:
            # Scroll down - zoom out
            self._zoom_out()
        elif event.num == 4 or event.delta > 0:
            # Scroll up - zoom in
            self._zoom_in()
    
    def _open_image(self):
        """Open an image file."""
        filetypes = [
            ("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff *.webp"),
            ("PNG files", "*.png"),
            ("JPEG files", "*.jpg *.jpeg"),
            ("All files", "*.*")
        ]
        
        filepath = filedialog.askopenfilename(
            title="Select Image",
            filetypes=filetypes
        )
        
        if filepath:
            try:
                # Load image
                self.original_image = Image.open(filepath)
                
                # Convert to RGB if necessary (handle RGBA, P mode, etc.)
                if self.original_image.mode in ('RGBA', 'LA'):
                    # Keep RGBA for transparency support
                    pass
                elif self.original_image.mode != 'RGB':
                    self.original_image = self.original_image.convert('RGB')
                
                # Create working copy
                self.working_image = self.original_image.copy()
                
                # Clear history
                self.history = []
                self._update_undo_button()
                
                # Store file path
                self.current_file_path = filepath
                
                # Update display
                self._update_display()
                
                # Enable save button
                self.btn_save.config(state=tk.NORMAL)
                
                # Update status
                w, h = self.original_image.size
                self.lbl_status.config(text=f"Loaded: {w}x{h}px", foreground="green")
                
                # Hide placeholder
                self.canvas.itemconfigure(self.placeholder_text, state='hidden')
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image:\n{str(e)}")
    
    def _select_output_folder(self):
        """Select output folder for saving."""
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self.output_dir = folder
            # Display shortened path
            display_path = folder if len(folder) < 40 else f"...{folder[-37:]}"
            self.lbl_output.config(text=display_path, foreground="black")
    
    def _update_display(self):
        """Update the canvas display with the current working image."""
        if not self.working_image:
            return
        
        # Get canvas size
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            # Canvas not ready yet
            self.root.after(100, self._update_display)
            return
        
        # Calculate base scale to fit in canvas
        img_width, img_height = self.working_image.size
        
        scale_x = canvas_width / img_width
        scale_y = canvas_height / img_height
        self.base_scale = min(scale_x, scale_y, 1.0)  # Never scale up beyond 100%
        
        # Apply zoom to scale factor
        self.scale_factor = self.base_scale * self.zoom_level
        
        # Create display image with zoom
        new_width = max(1, int(img_width * self.scale_factor))
        new_height = max(1, int(img_height * self.scale_factor))
        
        if self.scale_factor != 1.0:
            self.display_image = self.working_image.resize(
                (new_width, new_height), 
                Image.Resampling.LANCZOS
            )
        else:
            self.display_image = self.working_image.copy()
        
        # Convert to PhotoImage
        self.photo_image = ImageTk.PhotoImage(self.display_image)
        
        # Clear canvas and draw image
        self.canvas.delete("image")
        
        # Get canvas size for centering
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        # Calculate position (center if smaller than canvas)
        if new_width < canvas_width:
            x = (canvas_width - new_width) // 2
        else:
            x = 0
        
        if new_height < canvas_height:
            y = (canvas_height - new_height) // 2
        else:
            y = 0
        
        self.canvas_image = self.canvas.create_image(
            x, y,
            anchor=tk.NW,
            image=self.photo_image,
            tags="image"
        )
        
        # Store image offset for coordinate calculation
        self.image_offset_x = x
        self.image_offset_y = y
        
        # Update scroll region for zoomed image
        self.canvas.config(scrollregion=(0, 0, max(new_width, canvas_width), max(new_height, canvas_height)))
        
        # Update zoom label
        self._update_zoom_label()
    
    def _on_mouse_down(self, event):
        """Handle mouse button press - start selection."""
        if not self.working_image:
            return
        
        # Convert viewport coords to canvas coords (accounts for scroll)
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        
        # Convert canvas coords to image coords
        img_x = canvas_x - self.image_offset_x
        img_y = canvas_y - self.image_offset_y
        
        # Check if click is within image bounds
        if 0 <= img_x < self.display_image.width and 0 <= img_y < self.display_image.height:
            self.selection_start = (canvas_x, canvas_y)
            
            if self.drawing_mode == self.MODE_RECTANGLE:
                # Create selection rectangle
                self.selection_rect = self.canvas.create_rectangle(
                    canvas_x, canvas_y, canvas_x, canvas_y,
                    outline="#00ff00",
                    width=2,
                    dash=(4, 4),
                    tags="selection"
                )
            else:
                # Freehand mode - start collecting points
                self.freehand_points = [(canvas_x, canvas_y)]
                self.freehand_lines = []
    
    def _on_mouse_drag(self, event):
        """Handle mouse drag - update selection."""
        if not self.selection_start:
            return
        
        # Convert viewport coords to canvas coords (accounts for scroll)
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
            
        if self.drawing_mode == self.MODE_RECTANGLE:
            if self.selection_rect:
                # Update rectangle
                self.canvas.coords(
                    self.selection_rect,
                    self.selection_start[0], self.selection_start[1],
                    canvas_x, canvas_y
                )
        else:
            # Freehand mode - add point and draw line
            if self.freehand_points:
                last_x, last_y = self.freehand_points[-1]
                self.freehand_points.append((canvas_x, canvas_y))
                
                # Draw line segment
                line_id = self.canvas.create_line(
                    last_x, last_y, canvas_x, canvas_y,
                    fill="#00ff00",
                    width=2,
                    tags="freehand"
                )
                self.freehand_lines.append(line_id)
    
    def _on_mouse_up(self, event):
        """Handle mouse release - apply blur to selection."""
        if not self.selection_start or not self.working_image:
            return
        
        # Convert viewport coords to canvas coords (accounts for scroll)
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        
        if self.drawing_mode == self.MODE_RECTANGLE:
            self._finish_rectangle_selection(canvas_x, canvas_y)
        else:
            self._finish_freehand_selection()
        
        # Reset selection
        self.selection_start = None
    
    def _finish_rectangle_selection(self, end_x, end_y):
        """Finish rectangle selection and apply blur.
        
        Args:
            end_x: Canvas X coordinate of mouse release
            end_y: Canvas Y coordinate of mouse release
        """
        # Get selection bounds (already in canvas coords)
        x1, y1 = self.selection_start
        x2, y2 = end_x, end_y
        
        # Normalize coordinates
        x1, x2 = min(x1, x2), max(x1, x2)
        y1, y2 = min(y1, y2), max(y1, y2)
        
        # Delete selection rectangle
        if self.selection_rect:
            self.canvas.delete(self.selection_rect)
            self.selection_rect = None
        
        # Convert canvas coords to image coordinates
        img_x1 = int((x1 - self.image_offset_x) / self.scale_factor)
        img_y1 = int((y1 - self.image_offset_y) / self.scale_factor)
        img_x2 = int((x2 - self.image_offset_x) / self.scale_factor)
        img_y2 = int((y2 - self.image_offset_y) / self.scale_factor)
        
        # Clamp to image bounds
        img_width, img_height = self.working_image.size
        img_x1 = max(0, min(img_x1, img_width))
        img_y1 = max(0, min(img_y1, img_height))
        img_x2 = max(0, min(img_x2, img_width))
        img_y2 = max(0, min(img_y2, img_height))
        
        # Check if selection is valid (minimum size)
        if img_x2 - img_x1 < 5 or img_y2 - img_y1 < 5:
            return
        
        # Apply blur
        self._apply_blur_rectangle(img_x1, img_y1, img_x2, img_y2)
    
    def _finish_freehand_selection(self):
        """Finish freehand selection and apply blur."""
        # Delete freehand preview lines
        for line_id in self.freehand_lines:
            self.canvas.delete(line_id)
        self.freehand_lines = []
        
        # Need at least 3 points to form a region
        if len(self.freehand_points) < 3:
            self.freehand_points = []
            return
        
        # Convert canvas points to image coordinates
        img_points = []
        for x, y in self.freehand_points:
            img_x = int((x - self.image_offset_x) / self.scale_factor)
            img_y = int((y - self.image_offset_y) / self.scale_factor)
            img_points.append((img_x, img_y))
        
        # Apply blur to freehand region
        self._apply_blur_freehand(img_points)
        
        # Clear points
        self.freehand_points = []
    
    def _apply_blur_rectangle(self, x1, y1, x2, y2):
        """Apply blur effect to a rectangular region."""
        # Save current state to history
        self._save_to_history()
        
        # Get blur radius
        blur_radius = self.blur_var.get()
        
        # If blur radius is 0, skip blur (no effect)
        if blur_radius == 0:
            self.lbl_status.config(text="Blur radius is 0 - no effect applied", foreground="orange")
            return
        
        # Crop the region
        region = self.working_image.crop((x1, y1, x2, y2))
        
        # Apply Gaussian blur
        blurred_region = region.filter(ImageFilter.GaussianBlur(radius=blur_radius))
        
        # Paste back
        self.working_image.paste(blurred_region, (x1, y1))
        
        # Update display
        self._update_display()
        
        # Update status
        self.lbl_status.config(text=f"Blurred rectangle: ({x1},{y1}) to ({x2},{y2})", foreground="blue")
    
    def _apply_blur_freehand(self, points):
        """Apply blur effect to a freehand polygon region."""
        from PIL import ImageDraw
        
        # Save current state to history
        self._save_to_history()
        
        # Get blur radius
        blur_radius = self.blur_var.get()
        
        # If blur radius is 0, skip blur (no effect)
        if blur_radius == 0:
            self.lbl_status.config(text="Blur radius is 0 - no effect applied", foreground="orange")
            return
        
        # Get bounding box of points
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        x1, y1 = max(0, min(xs)), max(0, min(ys))
        x2, y2 = min(self.working_image.width, max(xs)), min(self.working_image.height, max(ys))
        
        # Ensure valid bounds
        if x2 <= x1 or y2 <= y1:
            return
        
        # Crop the bounding box region
        region = self.working_image.crop((x1, y1, x2, y2))
        
        # Apply Gaussian blur to the entire cropped region
        blurred_region = region.filter(ImageFilter.GaussianBlur(radius=blur_radius))
        
        # Create a mask for the polygon
        mask = Image.new('L', (x2 - x1, y2 - y1), 0)
        mask_draw = ImageDraw.Draw(mask)
        
        # Adjust points relative to bounding box
        adjusted_points = [(p[0] - x1, p[1] - y1) for p in points]
        
        # Draw filled polygon on mask
        mask_draw.polygon(adjusted_points, fill=255)
        
        # Composite: use blurred region where mask is white, original where black
        original_region = self.working_image.crop((x1, y1, x2, y2))
        result = Image.composite(blurred_region, original_region, mask)
        
        # Paste back
        self.working_image.paste(result, (x1, y1))
        
        # Update display
        self._update_display()
        
        # Update status
        self.lbl_status.config(text=f"Blurred freehand region ({len(points)} points)", foreground="blue")
    
    def _save_to_history(self):
        """Save current state to history for undo."""
        # Limit history size
        if len(self.history) >= self.MAX_HISTORY_STATES:
            self.history.pop(0)
        
        # Save a copy of the working image
        self.history.append(self.working_image.copy())
        
        # Update undo button
        self._update_undo_button()
    
    def _undo(self):
        """Undo the last blur operation."""
        if not self.history:
            return
        
        # Restore previous state
        self.working_image = self.history.pop()
        
        # Update display
        self._update_display()
        
        # Update undo button
        self._update_undo_button()
        
        # Update status
        self.lbl_status.config(text="Undo successful", foreground="orange")
    
    def _update_undo_button(self):
        """Update undo button state based on history."""
        if self.history:
            self.btn_undo.config(state=tk.NORMAL)
        else:
            self.btn_undo.config(state=tk.DISABLED)
    
    def _save_image(self):
        """Save the current working image."""
        if not self.working_image:
            messagebox.showwarning("Warning", "No image to save!")
            return
        
        # Determine output path
        if self.output_dir:
            output_folder = self.output_dir
        else:
            # Use same folder as input
            output_folder = os.path.dirname(self.current_file_path)
        
        # Generate filename with timestamp
        original_name = os.path.basename(self.current_file_path)
        name, ext = os.path.splitext(original_name)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        new_filename = f"{name}_censored_{timestamp}{ext}"
        
        output_path = os.path.join(output_folder, new_filename)
        
        try:
            # Save with original quality
            if ext.lower() in ['.jpg', '.jpeg']:
                self.working_image.save(output_path, quality=100, subsampling=0)
            elif ext.lower() == '.png':
                self.working_image.save(output_path, compress_level=0)
            else:
                self.working_image.save(output_path)
            
            # Update status
            self.lbl_status.config(text=f"Saved: {new_filename}", foreground="green")
            
            messagebox.showinfo("Success", f"Image saved to:\n{output_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save image:\n{str(e)}")


def main():
    """Entry point for the application."""
    root = tk.Tk()
    
    # Set theme
    style = ttk.Style()
    style.theme_use('clam')  # Modern look
    
    # Create app
    app = ImageCensorApp(root)
    
    # Run main loop
    root.mainloop()


if __name__ == "__main__":
    main()
