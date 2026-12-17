// Mirror's Edge: Backrooms | Windows launcher for Mirror's Edge (Steam 17410).
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;
using System.Diagnostics;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;

[assembly: System.Reflection.AssemblyTitle(Vacancy.Session.Title)]
[assembly: System.Reflection.AssemblyProduct(Vacancy.Session.Title)]

namespace Vacancy {
static class Program {
    [STAThread] static int Main(string[] args){
        bool created;
        using(var single=new Mutex(true,@"Local\Vacancy_Floor_0_ME17410_1",out created)){
            if(!created){
                if(args.Length==0)MessageBox.Show(Session.Title+" is already open. Switch to its window to play.",Session.Title,MessageBoxButtons.OK,MessageBoxIcon.Information);
                return 2;
            }
            try{
                if(args.Length!=0){
                    Session s=new Session(Console.WriteLine);
                    int seed=Session.Original;
                    if(args.Length>2||(args.Length==2&&(!int.TryParse(args[1],out seed)||seed<0||seed>999999)))return 3;
                    switch(args[0]){
                        case "--install":s.Install(seed);break;
                        case "--play":s.Play(seed);break;
                        case "--restore":s.Recover();break;
                        default:return 4;
                    }
                    return 0;
                }
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                using(MainForm form=new MainForm())Application.Run(form);
                return 0;
            }catch(Exception e){
                if(args.Length==0)MessageBox.Show(e.Message,Session.Title,MessageBoxButtons.OK,MessageBoxIcon.Error);
                else Console.Error.WriteLine(e.ToString());
                return 1;
            }finally{single.ReleaseMutex();}
        }
    }
}
internal sealed class MainForm:Form {
    static Color Ink=Color.FromArgb(25,26,21),Cream=Color.FromArgb(244,241,223),Lemon=Color.FromArgb(248,211,103);
    static Color Mute=Color.FromArgb(187,187,171),Alt=Color.FromArgb(53,55,46),Line=Color.FromArgb(75,76,64);
    readonly Session session;
    readonly Random rng=new Random();
    readonly TextBox seedBox;
    readonly Button play,reroll,featured,guide,how;
    readonly Label detail;
    readonly System.Windows.Forms.Timer activity;
    readonly Image hero;
    readonly Font small=Ft("Consolas",14,FontStyle.Regular);
    readonly Font cap=Ft("Consolas",15,FontStyle.Bold);
    readonly Font regular=Ft("Segoe UI",15,FontStyle.Regular);
    readonly Font series=Ft("Bahnschrift",26,FontStyle.Bold);
    readonly Font headline=Ft("Bahnschrift",70,FontStyle.Bold);
    readonly Font strap=Ft("Segoe UI",17,FontStyle.Regular);
    readonly Font control=Ft("Segoe UI",16,FontStyle.Bold);
    readonly Font action=Ft("Segoe UI",19,FontStyle.Bold);
    int seed=-1,installed=-1;int tick=0;
    bool busy=false,planning=false;
    static Font Ft(string name,float px,FontStyle style){return new Font(name,px,style,GraphicsUnit.Pixel);}
    public MainForm(){
        session=new Session(Status);
        Text=Session.Title;
        BackColor=Ink;ForeColor=Cream;
        AutoScaleMode=AutoScaleMode.None;
        StartPosition=FormStartPosition.CenterScreen;
        FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;
        ClientSize=new Size(816,505);DoubleBuffered=true;
        KeyPreview=true;
        Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        using(var im=Image.FromFile(Path.Combine(Session.Data,"Arch.png")))hero=new Bitmap(im);
        seedBox=new TextBox{Bounds=new Rectangle(51,342,138,38),MaxLength=6,Font=Ft("Consolas",30,FontStyle.Bold),BorderStyle=BorderStyle.None,BackColor=Cream,ForeColor=Ink,
            TextAlign=HorizontalAlignment.Center,ShortcutsEnabled=true,AccessibleName="Layout seed, up to six digits",TabIndex=0};
        seedBox.KeyPress+=delegate(object sender,KeyPressEventArgs e){if(!char.IsControl(e.KeyChar)&&(e.KeyChar<'0'||e.KeyChar>'9'))e.Handled=true;};
        seedBox.TextChanged+=delegate{Sync();};
        seedBox.Leave+=delegate{if(seed>=0)seedBox.Text=seed.ToString("D6");};
        Controls.Add(seedBox);
        reroll=Btn("New seed",213,333,118,50,Alt,Cream,control,1);
        featured=Btn("Featured",341,333,111,50,Ink,Cream,control,2);
        featured.FlatAppearance.BorderSize=1;featured.FlatAppearance.BorderColor=Line;
        play=Btn("Enter level   →",562,332,214,52,Lemon,Ink,action,3);
        play.FlatAppearance.MouseOverBackColor=Color.FromArgb(255,228,147);
        play.FlatAppearance.MouseDownBackColor=Color.FromArgb(222,179,57);
        guide=Btn("Floor plan  ↗",548,444,127,40,Ink,Cream,regular,4);
        how=Btn("Controls",680,444,96,40,Ink,Cream,regular,5);
        detail=new Label{Location=new Point(58,446),Size=new Size(487,37),BackColor=Ink,Font=regular,ForeColor=Mute,TextAlign=ContentAlignment.MiddleLeft,AutoEllipsis=true};
        Controls.Add(detail);
        reroll.Click+=delegate {
            int n=Session.Fresh(rng,seed,installed);
            seedBox.Text=n.ToString("D6");play.Focus();
        };
        featured.Click+=delegate{seedBox.Text=Session.Original.ToString("D6");play.Focus();};
        play.Click+=async delegate{await StartSession();};
        guide.Click+=async delegate{await OpenPlan();};
        how.Click+=delegate{ShowHelp();};
        activity=new System.Windows.Forms.Timer{Interval=110};
        activity.Tick+=delegate{tick=(tick+1)%100;Invalidate(new Rectangle(40,428,736,4));if(busy)guide.Enabled=session.InGame&&!planning;};
        AcceptButton=play;
        KeyDown+=delegate(object o,KeyEventArgs e){
            if(e.KeyCode==Keys.F1){ShowHelp();e.Handled=true;}
            if(e.Control&&e.KeyCode==Keys.R){reroll.PerformClick();e.Handled=true;e.SuppressKeyPress=true;}
            if(e.KeyCode==Keys.Escape&&!busy&&!planning)Close();
        };
        FormClosing+=delegate(object o,FormClosingEventArgs e){
            if((busy||planning)&&e.CloseReason==CloseReason.UserClosing){
                e.Cancel=true;Status(session.InGame?"Close the game before closing the launcher.":"Finishing the current operation…");
            }
        };
        Shown+=delegate{
            try{
                session.Recover();installed=session.Installed();
                seedBox.Text=(installed>=0?installed:Session.Original).ToString("D6");play.Focus();
            }catch(Exception e){ShowError(e);}
        };
    }
    Button Btn(string text,int x,int y,int w,int h,Color bg,Color fg,Font font,int order){
        var b=new Button{Bounds=new Rectangle(x,y,w,h),Text=text,BackColor=bg,ForeColor=fg,Font=font,
            FlatStyle=FlatStyle.Flat,UseVisualStyleBackColor=false,Cursor=Cursors.Hand,TabIndex=order,AccessibleName=text.Trim(' ','→','↗')};
        b.FlatAppearance.BorderSize=0;
        b.FlatAppearance.MouseOverBackColor=Color.FromArgb(70,72,61);
        b.FlatAppearance.MouseDownBackColor=Color.FromArgb(48,48,41);
        Controls.Add(b);
        return b;
    }
    protected override void OnPaint(PaintEventArgs e){
        base.OnPaint(e);var g=e.Graphics;
        g.SmoothingMode=SmoothingMode.AntiAlias;g.InterpolationMode=InterpolationMode.HighQualityBicubic;
        g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
        if(e.ClipRectangle.Top<287){
            // Frame the arch and its sign to the right of the full title.
            var banner=new Rectangle(0,0,1148,276);
            if(hero!=null){
                float h=hero.Width*((float)banner.Height/banner.Width);
                g.DrawImage(hero,banner,0,(hero.Height-h)*.45f,hero.Width,h,GraphicsUnit.Pixel);
            }
            using(var fade=new LinearGradientBrush(new Rectangle(-2,-1,684,278),Color.FromArgb(236,13,15,10),Color.FromArgb(0,13,15,10),LinearGradientMode.Horizontal)){
                fade.Blend=new Blend{Positions=new[]{0f,.42f,.8f,1f},Factors=new[]{0f,.1f,.74f,1f}};
                g.FillRectangle(fade,0,0,681,276);
            }
            using(var dark=new LinearGradientBrush(new Rectangle(0,103,816,174),Color.FromArgb(0,25,26,21),Color.FromArgb(111,25,26,21),LinearGradientMode.Vertical))
                g.FillRectangle(dark,0,104,816,172);
            using(var amber=new SolidBrush(Lemon)){
                g.FillRectangle(amber,40,39,17,22);g.FillRectangle(amber,57,39,4,4);
                g.FillRectangle(amber,57,43,4,18);
                using(var cut=new SolidBrush(Ink))g.FillRectangle(cut,44,43,13,18);
                g.FillPolygon(amber,new[]{new Point(45,45),new Point(53,43),new Point(53,64),new Point(45,61)});
                g.DrawString("LEVEL 0    /    SINGLE PLAYER",cap,amber,71,42);
            }
            using(var ivory=new SolidBrush(Cream)){
                g.DrawString("MIRROR'S EDGE:",series,ivory,37,88);
                g.DrawString("BACKROOMS",headline,ivory,27,118);
                g.DrawString("Three wings. Chained swings. No enemies.",strap,ivory,38,206);
            }
        }
        using(var muted=new SolidBrush(Mute)){
            g.DrawString("LAYOUT SEED",small,muted,39,302);
            g.DrawString("STEAM   /   2008",small,muted,562,302);
            g.DrawString("Use up to six digits. Each wing has a way out on both floors.",regular,muted,38,391);
        }
        using(var white=new SolidBrush(seedBox!=null&&seedBox.Enabled?Cream:Color.FromArgb(202,203,186)))
            g.FillRectangle(white,40,333,162,50);
        using(var lineBrush=new SolidBrush(Line))g.FillRectangle(lineBrush,40,429,736,1);
        using(var gold=new SolidBrush(Lemon)){
            g.FillEllipse(gold,41,461,8,8);
            if(busy||planning){
                int dx=(int)(588*(1-Math.Cos(tick*.02*Math.PI))*.5);
                g.FillRectangle(gold,40+dx,428,148,3);
            }
        }
    }
    void Sync(){
        if(play==null)return;
        int n;string t=seedBox.Text;
        seed=Int32.TryParse(t,out n)&&n>=0&&n<1000000&&t.Length>0&&t.Length<=6&&System.Text.RegularExpressions.Regex.IsMatch(t,@"^[0-9]+$")?n:-1;
        play.Enabled=seed>=0&&!busy&&!planning;
        guide.Enabled=seed>=0&&(!busy||session.InGame)&&!planning;
        seedBox.ReadOnly=busy||planning;seedBox.TabStop=!seedBox.ReadOnly;
        featured.Enabled=reroll.Enabled=!busy&&!planning;
        play.Text=busy?(session.InGame?"Playing":"Preparing…"):(seed>=0&&seed!=installed&&seed!=Session.Original?"Build && enter   →":"Enter level   →");
        if(!busy&&!planning)detail.Text=seed<0?"Type a seed from 0 to 999999.":seed==installed?"Installed  /  Ready to play":seed==Session.Original?"Featured floor  /  Ready to play":"Allow about a minute for a new floor.";
        if(busy||planning)activity.Start();else activity.Stop();
        Invalidate(new Rectangle(39,427,738,6));
    }
    void Status(string message){
        if(IsDisposed||!IsHandleCreated)return;
        if(InvokeRequired){BeginInvoke(new Action<string>(Status),message);return;}
        if(busy)play.Text=session.InGame?"Playing":"Preparing…";
        detail.Text=message;
    }
    async Task StartSession(){
        if(busy||planning||seed<0)return;
        int n=seed;busy=true;Sync();
        try{
            await Task.Run(delegate{session.Play(n);});
            installed=session.Installed();busy=false;Sync();
            Status("Session closed  /  Normal startup restored");
        }catch(Exception e){busy=false;Sync();ShowError(e);}
    }
    async Task OpenPlan(){
        if(seed<0||planning||(busy&&!session.InGame))return;
        int n=seed;planning=true;Sync();
        try{
            string file=await Task.Run(delegate{return session.Guide(n);});
            Process.Start(new ProcessStartInfo(file){UseShellExecute=true});
        }catch(Exception e){ShowError(e);}
        finally{planning=false;Sync();if(busy)Status("Playing seed "+n.ToString("D6"));}
    }
    void ShowHelp(){
        MessageBox.Show(this,
            "Look for 017 on either floor. Both ways lead on to Records. In Returns, follow the green EXIT upstairs or take the lift downstairs. Barge through red metal doors with silver kick plates. Plain office doors stay shut.\r\n\r\n"+
            "W A S D      Move\r\nMouse        Look\r\nSpace         Jump, climb, vault or release a swing\r\nLeft Shift     Crouch or slide\r\nEsc              Pause or return to the main menu\r\n\r\n"+
            "Left mouse or right trigger     Barge at close range\r\n\r\nSwing bars     Run straight, jump at the lip and let Faith catch. Tap Space on each forward swing. Aim through both bars in a pair.\r\n\r\nLong jumps     Back up for speed. Aim for the nearest lip and jump near the edge. Press Space to pull up if you catch it.\r\n\r\nWallruns     Jump onto a smooth wall at a shallow angle. For a high landing with a bar, stay on the wall until Faith grabs, then swing up.\r\n\r\nUnder a high shelf, run straight up the wall ahead with Space, tap Q to turn, then Space again to jump back to the ledge above you. Your game’s bindings take priority.\r\n\r\n"+
            "To generate a new floor, close the game first. New seed chooses a layout. Featured returns to 417017. Finish a run in one session, as campaign checkpoint saving is disabled.",
            Session.Title+"   ·   Controls",MessageBoxButtons.OK,MessageBoxIcon.Information);
    }
    void ShowError(Exception e){
        Status("The launcher couldn’t complete that step.");
        MessageBox.Show(this,e.Message,Session.Title,MessageBoxButtons.OK,MessageBoxIcon.Warning);
    }
    protected override void Dispose(bool disposing){
        if(disposing){
            if(activity!=null)activity.Dispose();
            if(hero!=null)hero.Dispose();
            foreach(Font f in new[]{small,cap,regular,series,headline,strap,control,action})if(f!=null)f.Dispose();
        }
        base.Dispose(disposing);
    }
}
}
