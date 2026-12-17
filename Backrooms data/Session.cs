// Mirror's Edge: Backrooms | local, single-player map lifecycle for the Windows Steam release.
// No injection, permanent input binds, console commands or edits to the game installation.
using System;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using System.Security.Cryptography;
using System.Linq;
using System.Threading;
using System.Collections.Generic;
using Microsoft.Win32;

namespace Vacancy {
internal sealed class Session {
    public const string Title="Mirror's Edge: Backrooms";
    // Retain the package name and state keys used by existing installations.
    public const int Original=417017;
    public const string FileName="BR_Vacancy_p.me1";
    public const string ReferenceHash="f1d780cc7d7f30d0a3a8717bddf71b0251678ad02a37e95090600264f1280090";
    public const string URL="BR_Vacancy_p?Game=TdGame.TdSPStoryGame?LoadCheckpoint=Arrival?AllowCPSaving=FALSE?AllowLevelAchievements=FALSE?OnlineMode=False";
    static readonly Encoding Bytes=Encoding.GetEncoding(28591);
    static readonly Regex LocalLine=new Regex(@"(?im)^[ \t]*LocalMap[ \t]*=[^\r\n]*");
    static readonly Regex IntroLine=new Regex(@"(?im)^[ \t]*StartupMovies[ \t]*=[ \t]*StartupMovie[ \t]*\r?\n");
    public static readonly string Root=Path.GetFullPath(AppDomain.CurrentDomain.BaseDirectory);
    public static readonly string Data=Path.Combine(Root,"Backrooms data");
    public static readonly string Reference=Path.Combine(Data,FileName);
    public static readonly string Python=Path.Combine(Data,@"Runtime\python.exe");
    public static readonly string Generator=Path.Combine(Data,"generate.py");
    public readonly string Td,Engine,Maps,Dest,State,Owner,Backup,Record;
    public Action<string> Report;
    public volatile bool InGame;
    public Session(Action<string> status,string td=null){
        Td=td??Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),@"EA Games\Mirror's Edge\TdGame");
        Engine=Path.Combine(Td,@"Config\TdEngine.ini");
        Maps=Path.Combine(Td,@"Published\CookedPC\Maps");
        State=Path.Combine(Td,"Vacancy");
        Owner=Path.Combine(State,"installed.txt");
        Backup=Path.Combine(State,"TdEngine.original");
        Record=Path.Combine(State,"launch.pending");
        Dest=Path.Combine(Maps,FileName);
        Report=status??delegate(string message){};
    }
    static string Steam(){
        string p=Registry.GetValue(@"HKEY_CURRENT_USER\Software\Valve\Steam","SteamPath",null) as string;
        foreach(string item in new[]{ p,Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86),"Steam") }){
            if (String.IsNullOrWhiteSpace(item))continue;
            string path=Path.GetFullPath(Path.Combine(item,"steam.exe"));
            if (File.Exists(path))return path;
        }
        throw new FileNotFoundException("Steam is missing. Start Steam and try again.");
    }
    public static string Hash(string file){
        using(var sha=SHA256.Create())
        using(var stream=new FileStream(file,FileMode.Open,FileAccess.Read,FileShare.Read,1048576,FileOptions.SequentialScan))
            return BitConverter.ToString(sha.ComputeHash(stream)).Replace("-","").ToLowerInvariant();
    }
    static string Digest(byte[] b){
        using(var sha=SHA256.Create())return BitConverter.ToString(sha.ComputeHash(b)).Replace("-","").ToLowerInvariant();
    }
    static string Q(string s){return "\""+s+"\"";}
    static string NewTemp(string path){return path+"."+Guid.NewGuid().ToString("N")+".tmp";}
    static void RejectLink(string path){
        if ((File.Exists(path)||Directory.Exists(path))&&(File.GetAttributes(path)&FileAttributes.ReparsePoint)!=0)
            throw new IOException("The launcher will not replace a link at "+path);
    }
    static void Commit(string temp,string path){
        RejectLink(path);
        if (File.Exists(path))File.Replace(temp,path,null);
        else File.Move(temp,path);
    }
    static void Atomic(string path,byte[] content){
        string temp=NewTemp(path);
        try{
            using(var f=new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None)){
                f.Write(content,0,content.Length);f.Flush(true);
            }
            Commit(temp,path);
        }finally{if (File.Exists(temp))File.Delete(temp);}
    }
    static void Text(string path,string str){Atomic(path,Encoding.UTF8.GetBytes(str));}
    public static bool Running(){
        Process[] found=Process.GetProcessesByName("MirrorsEdge");
        foreach(var p in found)p.Dispose();
        return found.Length>0;
    }
    static void Idle(){
        if (Running())throw new InvalidOperationException("Close Mirror’s Edge before changing or starting the level.");
    }
    void Ensure(){
        if (!File.Exists(Engine))throw new FileNotFoundException("Run the 2008 Mirror’s Edge once through Steam, then close it and reopen the launcher.");
        RejectLink(State);RejectLink(Engine);RejectLink(Dest);
        Directory.CreateDirectory(State);
    }
    static string Patch(string old){
        MatchCollection all=LocalLine.Matches(old);
        if (all.Count!=1||old.IndexOf('\0')>=0)throw new InvalidDataException("The game configuration has no unique LocalMap entry. No changes were made.");
        string before=all[0].Value;
        if (before.IndexOf("BR_Vacancy_p",StringComparison.OrdinalIgnoreCase)>=0)throw new InvalidDataException("The Backrooms startup setting is still present. Check TdGame\\Vacancy before launching.");
        string x=LocalLine.Replace(old,"LocalMap="+URL,1);
        return IntroLine.Replace(x,"",1);
    }
    internal void Arm(){
        if(File.Exists(Record))throw new InvalidOperationException("An unfinished session needs recovery.");
        Ensure();
        byte[] bytes=File.ReadAllBytes(Engine);
        byte[] patched=Bytes.GetBytes(Patch(Bytes.GetString(bytes)));
        Atomic(Backup,bytes);
        if (Hash(Backup)!=Digest(bytes))throw new IOException("Could not verify the temporary backup.");
        Text(Record,Digest(bytes)+"\n"+Digest(patched)+"\n");
        if (Hash(Engine)!=Digest(bytes))throw new IOException("Settings changed while launching. No changes were applied.");
        Atomic(Engine,patched);
    }
    // Restore the exact file when untouched. Merge only our changes if the
    // player altered video/audio settings during a session.
    internal void Restore(bool finalize){
        if (!File.Exists(Record))return;
        RejectLink(Record);RejectLink(Backup);RejectLink(Engine);
        string[] transaction=File.ReadAllLines(Record);
        if (transaction.Length<2||!File.Exists(Backup)||Hash(Backup)!=transaction[0])
            throw new IOException("The recovery copy needs checking in "+State);
        byte[] original=File.ReadAllBytes(Backup);
        string old=Bytes.GetString(original);
        if (Digest(Bytes.GetBytes(Patch(old)))!=transaction[1])throw new IOException("The saved start settings are inconsistent.");
        byte[] bytes=File.ReadAllBytes(Engine);
        string fingerprint=Digest(bytes);
        if (fingerprint!=transaction[0]){
            if (fingerprint==transaction[1])Atomic(Engine,original);
            else {
                string current=Bytes.GetString(bytes);
                string edited=current;
                Match local=LocalLine.Match(current);
                if (local.Success&&local.Value.IndexOf("BR_Vacancy_p",StringComparison.OrdinalIgnoreCase)>=0){
                    edited=LocalLine.Replace(edited,delegate(Match m){return LocalLine.Match(old).Value;},1);
                }
                // Preserve player settings in every other section.
                Match movie=IntroLine.Match(old);
                if(movie.Success&&!IntroLine.IsMatch(edited)&&edited.IndexOf("StartupMovies=",StringComparison.OrdinalIgnoreCase)<0){
                    Regex section=new Regex(@"(?im)^\[FullScreenMovie\][ \t]*\r?\n");
                    edited=section.Replace(edited,delegate(Match m){return m.Value+movie.Value;},1);
                }
                if(edited!=current){
                    if(Hash(Engine)!=fingerprint)throw new IOException("Settings are being updated. Close the game, then reopen the launcher to recover.");
                    Atomic(Engine,Bytes.GetBytes(edited));
                }
            }
        }
        if (finalize)File.Delete(Record);
    }
    public void Recover(){
        if(!File.Exists(Record)||Running())return;
        Report("Restoring normal startup");
        Restore(true);
    }
    static int SeedValue(string val){
        int n;
        if(val==null||!Regex.IsMatch(val,@"^\d{1,6}$")||!int.TryParse(val,out n)||n>999999)return -1;
        return n;
    }
    const string Version="Vacancy-14";
    static uint Mix(int seed){
        unchecked{
            uint n=(uint)(seed+56591);
            n=(n^(n>>16))*0x7feb352dU;
            n=(n^(n>>15))*0x846ca68bU;
            return n^(n>>16);
        }
    }
    public static int Signature(int seed){return (int)(Mix(seed)%90);}
    static readonly int[] FirstWingRanks={0,1,0,2,2,1};
    public static int FirstWing(int seed){return FirstWingRanks[(Mix(seed)>>16)%6];}
    public static int SwingOrder(int seed){return (int)((Mix(seed)>>8)%6);}
    static readonly int[] Entrances={16,21,2,3,25,17,6,7,8,9,10,11,12,13,14,15,0,5,18,19,20,1,22,23,24,4};
    public static int Approach(int seed){return Entrances[Mix(seed)%26];}
    // Keep the visible choices in step with rooms.py and crossings.py.
    // Two slots can draw the same scene or the same sequence.
    public static int Room(int seed){
        int i=(int)((Mix(seed)>>5)%16);
        if(i==15 || (i==6&&Approach(seed)==0))return 1;
        if(i==10&&Approach(seed)==5)return 11;
        return i;
    }
    public static int Sequence(int seed){
        int i=(int)((Mix(seed)>>12)%8);
        return i==6?1:i;
    }
    public static bool Different(int a,int b){
        if(b<0)return true;
        int x=Signature(a),y=Signature(b);
        return Approach(a)!=Approach(b)&&x%6!=y%6 && x/6%3!=y/6%3 && Room(a)!=Room(b)
            &&FirstWing(a)!=FirstWing(b)&&SwingOrder(a)!=SwingOrder(b)&&Sequence(a)!=Sequence(b);
    }
    public static int Fresh(Random rng,int selected,int installed){
        int n;
        do{ n=rng.Next(1,1000000); }
        while(n==Original||!Different(n,selected)||!Different(n,installed));
        return n;
    }
    static bool Owned(string marker){return marker==Version||marker=="Vacancy-13"||marker=="Vacancy-12"||marker=="Vacancy-11"||marker=="Vacancy-10"||marker=="Vacancy-9"||marker=="Vacancy-8"||marker=="Vacancy-7"||marker=="Vacancy-6"||marker=="Vacancy-5"||marker=="Vacancy-4"||marker=="Vacancy-3"||marker=="Vacancy-2"||marker=="Vacancy-1";}
    public int Installed(){
        if (!File.Exists(Dest)||!File.Exists(Owner))return -1;
        string[] stamp=File.ReadAllLines(Owner);
        if(stamp.Length<3||!Owned(stamp[0]))return -1;
        return SeedValue(stamp[1]);
    }
    bool SafeMap(out string current){
        current=null;
        if(!File.Exists(Dest))return true;
        RejectLink(Dest);
        current=Hash(Dest);
        if(current==ReferenceHash)return true;
        if(File.Exists(Owner)){
            string[] data=File.ReadAllLines(Owner);
            if(data.Length>=3&&Owned(data[0])&&(data[2]==current||(data.Length>=4&&data[3]==current)))return true;
        }
        return false;
    }
    string Generate(int seed,string kind,string output){
        if(seed<0||seed>999999)throw new ArgumentOutOfRangeException("seed");
        if(!File.Exists(Python)||!File.Exists(Generator))throw new FileNotFoundException("Keep Mirror's Edge - Backrooms.exe beside the Backrooms data folder.");
        var info=new ProcessStartInfo(Python,"-B -u "+Q(Generator)+" "+kind+" "+seed+" "+Q(output)){
            WorkingDirectory=Data,UseShellExecute=false,CreateNoWindow=true,RedirectStandardError=true,RedirectStandardOutput=true
        };
        using(var gen=new Process{StartInfo=info}){
            var errors=new StringBuilder();
            gen.ErrorDataReceived+=delegate(object o,DataReceivedEventArgs e){if (e.Data!=null&&errors.Length<4096)errors.AppendLine(e.Data);};
            gen.Start();gen.BeginErrorReadLine();
            string line,hash="";
            while ((line=gen.StandardOutput.ReadLine())!=null){
                if(line.StartsWith("SHA256 ")){hash=line.Substring(7).Trim();continue;}
                if(line.Length!=0)Report(line);
            }
            gen.WaitForExit();
            if(gen.ExitCode!=0||!File.Exists(output))throw new ApplicationException("The floor could not be generated. The previous map is untouched.\n\n"+errors.ToString().Trim());
            return hash;
        }
    }
    public string Guide(int seed){
        string featured=Path.Combine(Root,"Floor plan - 417017.html");
        if(seed==Original&&File.Exists(featured))return featured;
        string folder=Path.Combine(Data,"Plans","v14");
        Directory.CreateDirectory(folder);
        string path=Path.Combine(folder,"Floor plan - "+seed.ToString("D6")+".html");
        if (!File.Exists(path)){
            string temp=NewTemp(path);
            try{Generate(seed,"plan",temp);Commit(temp,path);}
            finally{if(File.Exists(temp))File.Delete(temp);}
        }
        return path;
    }
    static void CheckLevel(string file,string expected){
        using (var reader=new BinaryReader(File.OpenRead(file))){
            if (reader.ReadUInt32()!=0x9e2a83c1||reader.ReadUInt16()!=536||reader.ReadUInt16()!=43||reader.BaseStream.Length<30000000)
                throw new InvalidDataException("The level header is incomplete.");
        }
        if(Hash(file)!=expected)throw new InvalidDataException("The level verification failed. The existing map is untouched.");
    }
    public void Install(int seed){
        Idle();Ensure();Recover();
        if (seed<0||seed>999999)throw new ArgumentOutOfRangeException("seed");
        string old;
        if(!SafeMap(out old))throw new IOException("A different file already uses "+Dest+". It was left untouched.");
        if(old!=null){
            bool same=seed==Original&&old==ReferenceHash;
            if(!same&&seed!=Original&&Installed()==seed){
                var stamp=File.ReadAllLines(Owner);
                same=stamp.Length>=3&&stamp[0]==Version&&stamp[2]==old;
            }
            if (same){
                Report("Using the installed floor");
                if(Installed()!=seed||File.ReadAllLines(Owner)[0]!=Version)Text(Owner,Version+"\n"+seed+"\n"+old+"\n");
                return;
            }
        }
        Directory.CreateDirectory(Maps);
        string temp=NewTemp(Dest);
        try{
            string next;
            if(seed==Original&&File.Exists(Reference)){
                Report("Preparing the featured floor");
                File.Copy(Reference,temp,false);next=ReferenceHash;
            } else next=Generate(seed,"map",temp);
            Report("Checking the native map");
            CheckLevel(temp,next);
            Idle();
            string now;
            if(!SafeMap(out now)||now!=old)throw new IOException("The custom map changed while building, so it was not replaced.");
            // The previous fingerprint is valid during an interrupted atomic replacement.
            Text(Owner,Version+"\n"+seed+"\n"+next+"\n"+(old??"")+"\n");
            Commit(temp,Dest);
            Text(Owner,Version+"\n"+seed+"\n"+next+"\n");
        }finally{if(File.Exists(temp))File.Delete(temp);}
    }
    public void Play(int seed){
        Idle();
        string steam=Steam();
        Install(seed);
        Idle();
        try{
            Report("Starting Mirror’s Edge through Steam");
            Arm();
            using(var launch=Process.Start(new ProcessStartInfo(steam,"-applaunch 17410"){
                UseShellExecute=false,WorkingDirectory=Path.GetDirectoryName(steam),WindowStyle=ProcessWindowStyle.Hidden
            })){}
            Stopwatch waiting=Stopwatch.StartNew();
            while (!Running()&&waiting.Elapsed.TotalSeconds<90)Thread.Sleep(350);
            if (!Running())throw new TimeoutException("Steam hasn’t opened the game. Sign in to Steam and try Play again.");
            InGame=true;
            Report("Loading the floor");
            Stopwatch active=Stopwatch.StartNew();
            bool early=false;int quietTicks=0;
            while(quietTicks<3){
                Thread.Sleep(700);
                if(!Running()){quietTicks++;continue;}
                quietTicks=0;
                if(!early&&active.Elapsed.TotalSeconds>=22){
                    try{
                        Restore(false);early=true;
                        Report("Playing seed "+seed.ToString("D6")+"   /   Normal startup restored");
                    }catch(IOException){ /* Retry after the game releases the file. */ }
                }
            }
        }finally{
            InGame=false;
            if(File.Exists(Record)){
                for(int i=0;;i++){
                    try{Restore(true);break;}
                    catch(IOException){if(i>=6)throw;Thread.Sleep(450);}
                }
            }
        }
        Report("Session closed   /   Normal startup restored");
    }
}
}
